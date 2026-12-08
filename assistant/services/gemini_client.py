from types import SimpleNamespace

from django.conf import settings
from google import genai
from google.genai import types


class GeminiAIClient:

    def __init__(self):

        api_key = settings.GEMINI_API_KEY

        if not api_key:
            raise ValueError("GEMINI_API_KEY is not configured.")

        # Configure API timeout: 30 seconds
        http_options = types.HttpOptions(timeout=30000)

        self.client = genai.Client(
            api_key=api_key,
            http_options=http_options,
        )

    class Responses:

        def __init__(self, client):
            self.client = client

        def create(self, model, instructions, input):

            response = self.client.models.generate_content(
                model=model,
                contents=input,
                config=types.GenerateContentConfig(
                    system_instruction=instructions,
                    temperature=0.2,
                ),
            )

            output_text = response.text

            if not output_text or not output_text.strip():
                raise ValueError("Gemini returned an empty response.")

            return SimpleNamespace(output_text=output_text.strip())

    @property
    def responses(self):
        return self.Responses(self.client)
