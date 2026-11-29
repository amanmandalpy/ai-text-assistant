from django.conf import settings

from .mock_client import MockAIClient
from .ai_client import get_ai_client


def get_ai_client_instance():

    if settings.AI_MODE == "mock":
        return MockAIClient()

    elif settings.AI_MODE == "openai":
        return get_ai_client()

    else:
        raise ValueError(f"Unsupported AI mode: {settings.AI_MODE}")
