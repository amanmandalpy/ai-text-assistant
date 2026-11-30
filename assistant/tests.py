from unittest.mock import Mock

from django.test import SimpleTestCase

from .services.ai_service import generate_ai_response

from django.test import override_settings
from unittest.mock import patch
from assistant.services.client_factory import get_ai_client_instance
from assistant.services.mock_client import MockAIClient
from assistant.services.ai_client import get_ai_client
import openai
import httpx
from assistant.services.error_handler import get_error_message
from unittest.mock import patch
from assistant.services.logger import logger
from django.test import TestCase
from django.urls import reverse
from unittest.mock import patch

from django.test import TestCase
from django.urls import reverse
from assistant.models import ChatHistory

from assistant.models import ChatHistory


class AIServiceTests(SimpleTestCase):

    def test_empty_text_raises_value_error(self):
        client = Mock()

        with self.assertRaises(ValueError):
            generate_ai_response(
                client=client, user_text="", action="explain", model="test-model"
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
        # Fake AI client
        client = Mock()

        # Fake AI response
        client.responses.create.return_value.output_text = (
            "Django is a Python web framework."
        )

        # Call service
        result = generate_ai_response(
            client=client,
            user_text="Explain Django",
            action="explain",
            model="test-model",
        )

        # Verify response
        self.assertEqual(result, "Django is a Python web framework.")

        # Verify API call
        client.responses.create.assert_called_once_with(
            model="test-model",
            instructions=(
                "Explain the text in simple English " "with a simple example."
            ),
            input="Explain Django",
        )

    # def test_generate_explanation(self):

    #     # Create a fake AI client
    #     client = Mock()

    #     # Define fake AI response
    #     client.responses.create.return_value.output_text = (
    #         "Django is a Python web framework."
    #     )

    #     # Call our service
    #     result = generate_ai_response(
    #         client=client,
    #         user_text="Explain Django",
    #         action="explain",
    #         model="test-model",
    #     )

    #     # Check the result
    #     self.assertEqual(result, "Django is a Python web framework.")

    #     # Verify API request arguments
    #     client.responses.create.assert_called_once_with(
    #         model="test-model",
    #         instructions=(
    #             "Explain the text in simple English " "with a simple example."
    #         ),
    #         input="Explain Django",
    #     )


class ClientFactoryTests(SimpleTestCase):

    @override_settings(AI_MODE="mock")
    def test_returns_mock_client(self):
        client = get_ai_client_instance()

        self.assertIsInstance(client, MockAIClient)

    @override_settings(AI_MODE="openai")
    @patch("assistant.services.client_factory.get_ai_client")
    def test_returns_openai_client(self, mock_get_ai_client):
        fake_client = Mock()
        mock_get_ai_client.return_value = fake_client

        client = get_ai_client_instance()

        self.assertIs(client, fake_client)
        mock_get_ai_client.assert_called_once()

    @override_settings(AI_MODE="invalid")
    def test_invalid_mode_raises_error(self):

        with self.assertRaises(ValueError):
            get_ai_client_instance()


class OpenAIClientConfigTests(SimpleTestCase):

    @patch("assistant.services.ai_client.os.getenv", return_value=None)
    def test_missing_api_key_raises_error(self, mock_getenv):

        with self.assertRaisesMessage(ValueError, "OPENAI_API_KEY is not configured."):
            get_ai_client()


class ErrorHandlerTests(SimpleTestCase):

    def test_timeout_error(self):
        request = httpx.Request("POST", "https://api.openai.com/v1/responses")

        error = openai.APITimeoutError(request=request)

        result = get_error_message(error)

        self.assertEqual(result, "Request timed out. Please try again.")

    def test_connection_error(self):
        request = httpx.Request("POST", "https://api.openai.com/v1/responses")

        error = openai.APIConnectionError(request=request)

        result = get_error_message(error)

        self.assertEqual(result, "Connection problem. Please try again.")


class LoggingTests(SimpleTestCase):

    @patch("assistant.services.logger.logger.info")
    def test_info_logging(self, mock_logger):

        logger.info("AI Assistant started")

        mock_logger.assert_called_once_with("AI Assistant started")

    @patch("assistant.services.logger.logger.error")
    def test_error_logging(self, mock_logger):

        logger.error("AI request failed")

        mock_logger.assert_called_once_with("AI request failed")


class AssistantViewTests(TestCase):

    @patch("assistant.views.generate_ai_response")
    @patch("assistant.views.get_ai_client_instance")
    def test_home_post_success(self, mock_get_client, mock_generate_response):
        mock_get_client.return_value = Mock()
        mock_generate_response.return_value = "Django is a web framework."

        response = self.client.post(
            reverse("home"),
            {
                "user_text": "Explain Django",
                "action": "explain",
            },
        )
        # Verify database record
        self.assertEqual(ChatHistory.objects.count(), 1)

        chat = ChatHistory.objects.first()

        self.assertEqual(chat.user_message, "Explain Django")

        self.assertEqual(chat.ai_response, "Django is a web framework.")

        self.assertEqual(chat.action, "explain")
        self.assertEqual(response.status_code, 200)

        self.assertContains(response, "Django is a web framework.")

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
        self.assertEqual(response.context["result"], "")
        self.assertEqual(response.status_code, 200)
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

    @patch("assistant.views.generate_ai_response")
    @patch("assistant.views.get_ai_client_instance")
    def test_ai_service_unexpected_error(self, mock_get_client, mock_generate_response):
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

        self.assertContains(response, "Something went wrong. Please try again.")


class ChatHistoryTests(TestCase):

    def setUp(self):
        self.chat = ChatHistory.objects.create(
            user_message="Explain Django",
            ai_response="Django is a Python web framework.",
            action="explain",
        )

    def test_chat_history_is_saved(self):
        chat = ChatHistory.objects.get(id=self.chat.id)

        self.assertEqual(chat.user_message, "Explain Django")
        self.assertEqual(chat.ai_response, "Django is a Python web framework.")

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
