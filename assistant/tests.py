from unittest.mock import Mock

from django.test import SimpleTestCase

from .services.ai_service import generate_ai_response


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
