from django.conf import settings
from .gemini_client import GeminiAIClient


def get_ai_client_instance():

    if settings.AI_MODE == "gemini":
        return GeminiAIClient()

    raise ValueError(f"Unsupported AI mode: {settings.AI_MODE}")
