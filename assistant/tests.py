from unittest.mock import Mock, patch

import httpx

from django.contrib.auth import get_user_model
from django.test import SimpleTestCase, TestCase, override_settings
from django.urls import reverse

from google.genai import errors as genai_errors

from assistant.models import ChatHistory
from assistant.services.ai_service import generate_ai_response
from assistant.services.prompt_builder import build_prompt
from assistant.services.client_factory import get_ai_client_instance
from assistant.services.logger import logger

User = get_user_model()


# ==========================================
# 1. AI SERVICE TESTS
# ==========================================


class AIServiceTests(SimpleTestCase):

    def test_empty_text_raises_value_error(self):
        client = Mock()

        with self.assertRaises(ValueError):
            generate_ai_response(
                client=client,
                user_text="",
                action="explain",
                model="test-model",
            )

        client.responses.create.assert_not_called()

    def test_invalid_action_raises_value_error(self):
        client = Mock()

        with self.assertRaises(ValueError):
            generate_ai_response(
                client=client,
                user_text="Hello Django",
                action="invalid",
                model="test-model",
            )

        client.responses.create.assert_not_called()

    def test_generate_explanation(self):
        client = Mock()

        client.responses.create.return_value.output_text = (
            "Django is a Python web framework."
        )

        result = generate_ai_response(
            client=client,
            user_text="Explain Django",
            action="explain",
            model="test-model",
        )

        self.assertEqual(
            result,
            "Django is a Python web framework.",
        )

        expected_prompt = build_prompt(
            "Explain Django",
            "explain",
        )

        client.responses.create.assert_called_once_with(
            model="test-model",
            instructions=expected_prompt["instructions"],
            input=expected_prompt["input"],
        )


# ==========================================
# 2. GEMINI CLIENT FACTORY TESTS
# ==========================================


class ClientFactoryTests(SimpleTestCase):

    @override_settings(AI_MODE="gemini")
    @patch("assistant.services.client_factory.GeminiAIClient")
    def test_returns_gemini_client(self, mock_gemini_client):

        fake_client = Mock()
        mock_gemini_client.return_value = fake_client

        client = get_ai_client_instance()

        self.assertIs(client, fake_client)
        mock_gemini_client.assert_called_once_with()

    @override_settings(AI_MODE="invalid")
    def test_invalid_mode_raises_error(self):

        with self.assertRaisesMessage(
            ValueError,
            "Unsupported AI mode: invalid",
        ):
            get_ai_client_instance()


# ==========================================
# 3. LOGGING TESTS
# ==========================================


class LoggingTests(SimpleTestCase):

    @patch("assistant.services.logger.logger.info")
    def test_info_logging(self, mock_logger):

        logger.info("AI Assistant started")

        mock_logger.assert_called_once_with("AI Assistant started")

    @patch("assistant.services.logger.logger.error")
    def test_error_logging(self, mock_logger):

        logger.error("AI request failed")

        mock_logger.assert_called_once_with("AI request failed")


# ==========================================
# 4. ASSISTANT VIEW TESTS
# ==========================================


class AssistantViewTests(TestCase):

    def setUp(self):

        self.user = User.objects.create_user(
            username="assistant_test_user",
            password="TestPassword123!",
        )

        self.client.force_login(self.user)

    @patch("assistant.views.generate_ai_response")
    @patch("assistant.views.get_ai_client_instance")
    def test_home_post_success(
        self,
        mock_get_client,
        mock_generate_response,
    ):

        mock_get_client.return_value = Mock()

        mock_generate_response.return_value = "Django is a web framework."

        response = self.client.post(
            reverse("home"),
            {
                "user_text": "Explain Django",
                "action": "explain",
            },
        )

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            ChatHistory.objects.count(),
            1,
        )

        chat = ChatHistory.objects.first()

        self.assertEqual(
            chat.user_message,
            "Explain Django",
        )

        self.assertEqual(
            chat.ai_response,
            "Django is a web framework.",
        )

        self.assertEqual(chat.action, "explain")

        self.assertEqual(chat.user, self.user)

        self.assertContains(
            response,
            "Django is a web framework.",
        )

        mock_generate_response.assert_called_once()

    def test_home_get_request(self):

        response = self.client.get(reverse("home"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "user_text")

    def test_home_invalid_form(self):

        response = self.client.post(
            reverse("home"),
            {
                "user_text": "",
                "action": "explain",
            },
        )

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            response.context["result"],
            "",
        )

        self.assertFalse(response.context["form"].is_valid())

    def test_invalid_action_does_not_call_ai(self):

        with patch("assistant.views.get_ai_client_instance") as mock_client:

            response = self.client.post(
                reverse("home"),
                {
                    "user_text": "Explain Django",
                    "action": "invalid",
                },
            )

        self.assertEqual(response.status_code, 200)

        self.assertFalse(response.context["form"].is_valid())

        mock_client.assert_not_called()

    def test_empty_text_does_not_call_ai(self):

        with patch("assistant.views.get_ai_client_instance") as mock_client:

            response = self.client.post(
                reverse("home"),
                {
                    "user_text": "",
                    "action": "explain",
                },
            )

        self.assertEqual(response.status_code, 200)

        self.assertFalse(response.context["form"].is_valid())

        mock_client.assert_not_called()

    # --------------------------------------
    # Gemini API Error Tests
    # --------------------------------------

    def test_gemini_rate_limit_error(self):

        self.assert_gemini_api_error(
            429,
            "API rate limit reached. Please wait and try again.",
        )

    def test_gemini_service_unavailable_error(self):

        self.assert_gemini_api_error(
            503,
            "AI service is temporarily busy. Please try again later.",
        )

    def test_gemini_timeout_error(self):

        self.assert_gemini_api_error(
            504,
            "AI service timed out. Please try again.",
        )

    def test_gemini_authentication_error(self):

        for status_code in (401, 403):

            with self.subTest(status_code=status_code):

                self.assert_gemini_api_error(
                    status_code,
                    "AI API configuration or request error. "
                    "Please check the configuration.",
                )

    def assert_gemini_api_error(
        self,
        status_code,
        expected_message,
    ):

        api_error = genai_errors.APIError(
            code=status_code,
            response_json={
                "message": "Simulated Gemini API error",
            },
        )

        with (
            patch("assistant.views.get_ai_client_instance") as mock_client,
            patch("assistant.views.generate_ai_response") as mock_generate,
        ):

            mock_client.return_value = Mock()
            mock_generate.side_effect = api_error

            response = self.client.post(
                reverse("home"),
                {
                    "user_text": "Explain Django clearly",
                    "action": "explain",
                },
            )

        self.assertEqual(response.status_code, 200)

        self.assertContains(
            response,
            expected_message,
        )

        self.assertEqual(
            ChatHistory.objects.count(),
            0,
        )

    # --------------------------------------
    # Unexpected Error Test
    # --------------------------------------

    @patch("assistant.views.generate_ai_response")
    @patch("assistant.views.get_ai_client_instance")
    def test_ai_service_unexpected_error(
        self,
        mock_get_client,
        mock_generate_response,
    ):

        mock_get_client.return_value = Mock()

        mock_generate_response.side_effect = Exception("Unexpected API failure")

        response = self.client.post(
            reverse("home"),
            {
                "user_text": "Explain Django",
                "action": "explain",
            },
        )

        self.assertEqual(response.status_code, 200)

        self.assertContains(
            response,
            "Something went wrong. Please try again.",
        )

        self.assertEqual(
            ChatHistory.objects.count(),
            0,
        )

    def test_gemini_network_timeout(self):

        with (
            patch("assistant.views.get_ai_client_instance"),
            patch(
                "assistant.views.generate_ai_response",
                side_effect=httpx.TimeoutException("Simulated timeout"),
            ),
        ):

            response = self.client.post(
                reverse("home"),
                {
                    "user_text": "Explain Django in simple words",
                    "action": "explain",
                },
            )

        self.assertContains(
            response,
            "The AI service took too long to respond.",
        )

        self.assertEqual(
            ChatHistory.objects.count(),
            0,
        )

    def test_gemini_connection_error(self):

        with (
            patch("assistant.views.get_ai_client_instance"),
            patch(
                "assistant.views.generate_ai_response",
                side_effect=httpx.ConnectError("Simulated connection failure"),
            ),
        ):

            response = self.client.post(
                reverse("home"),
                {
                    "user_text": "Explain Django in simple words",
                    "action": "explain",
                },
            )

        self.assertContains(
            response,
            "Could not connect to the AI service.",
        )

        self.assertEqual(
            ChatHistory.objects.count(),
            0,
        )


# ==========================================
# 5. CHAT HISTORY TESTS
# ==========================================


class ChatHistoryTests(TestCase):

    def setUp(self):

        self.user = User.objects.create_user(
            username="chat_test_user",
            password="TestPassword123!",
        )

        self.other_user = User.objects.create_user(
            username="other_chat_user",
            password="TestPassword456!",
        )

        self.client.force_login(self.user)

        self.chat = ChatHistory.objects.create(
            user=self.user,
            user_message="Explain Django",
            ai_response="Django is a Python web framework.",
            action="explain",
        )

    def test_chat_detail_success(self):

        response = self.client.get(reverse("chat_detail", args=[self.chat.id]))

        self.assertEqual(response.status_code, 200)

        self.assertContains(response, "Explain Django")

        self.assertContains(
            response,
            "Django is a Python web framework.",
        )

    def test_chat_detail_not_found(self):

        response = self.client.get(reverse("chat_detail", args=[99999]))

        self.assertEqual(response.status_code, 404)

    def test_chat_history_is_saved(self):

        chat = ChatHistory.objects.get(id=self.chat.id)

        self.assertEqual(
            chat.user_message,
            "Explain Django",
        )

        self.assertEqual(
            chat.ai_response,
            "Django is a Python web framework.",
        )

        self.assertEqual(chat.user, self.user)

    def test_delete_chat_success(self):

        response = self.client.post(reverse("delete_chat", args=[self.chat.id]))

        self.assertEqual(response.status_code, 302)

        self.assertFalse(ChatHistory.objects.filter(id=self.chat.id).exists())

    def test_delete_chat_get_not_allowed(self):

        response = self.client.get(reverse("delete_chat", args=[self.chat.id]))

        self.assertEqual(response.status_code, 405)

    def test_delete_nonexistent_chat(self):

        response = self.client.post(reverse("delete_chat", args=[99999]))

        self.assertEqual(response.status_code, 404)

    # --------------------------------------
    # User Data Privacy Tests
    # --------------------------------------

    def test_user_cannot_view_other_users_chat(self):

        other_chat = ChatHistory.objects.create(
            user=self.other_user,
            user_message="Private question",
            ai_response="Private response",
            action="explain",
        )

        response = self.client.get(reverse("chat_detail", args=[other_chat.id]))

        self.assertEqual(response.status_code, 404)

    def test_user_cannot_delete_other_users_chat(self):

        other_chat = ChatHistory.objects.create(
            user=self.other_user,
            user_message="Private question",
            ai_response="Private response",
            action="explain",
        )

        response = self.client.post(reverse("delete_chat", args=[other_chat.id]))

        self.assertEqual(response.status_code, 404)

        self.assertTrue(ChatHistory.objects.filter(id=other_chat.id).exists())


# ==========================================
# 6. AUTHENTICATION TESTS
# ==========================================


class AuthenticationTests(TestCase):

    def setUp(self):

        self.user = User.objects.create_user(
            username="auth_test_user",
            password="TestPassword123!",
        )

    def test_register_page_loads(self):

        response = self.client.get(reverse("register"))

        self.assertEqual(response.status_code, 200)

    def test_registration_success(self):

        response = self.client.post(
            reverse("register"),
            {
                "username": "new_test_user",
                "password1": "StrongPassword123!",
                "password2": "StrongPassword123!",
            },
        )

        self.assertEqual(response.status_code, 302)

        new_user = User.objects.get(username="new_test_user")

        self.assertTrue(new_user.check_password("StrongPassword123!"))

        self.assertTrue(response.wsgi_request.user.is_authenticated)

    def test_login_page_loads(self):

        response = self.client.get(reverse("login"))

        self.assertEqual(response.status_code, 200)

    def test_login_success(self):

        response = self.client.post(
            reverse("login"),
            {
                "username": "auth_test_user",
                "password": "TestPassword123!",
            },
        )

        self.assertEqual(response.status_code, 302)

        self.assertTrue(response.wsgi_request.user.is_authenticated)

    def test_login_invalid_password(self):

        response = self.client.post(
            reverse("login"),
            {
                "username": "auth_test_user",
                "password": "WrongPassword123!",
            },
        )

        self.assertEqual(response.status_code, 200)

        self.assertFalse(response.wsgi_request.user.is_authenticated)

    def test_logout_success(self):

        self.client.force_login(self.user)

        response = self.client.post(reverse("logout"))

        self.assertEqual(response.status_code, 302)

        self.assertNotIn(
            "_auth_user_id",
            self.client.session,
        )

    def test_anonymous_user_redirected_from_home(self):

        response = self.client.get(reverse("home"))

        self.assertEqual(response.status_code, 302)

        self.assertIn(
            reverse("login"),
            response.url,
        )
