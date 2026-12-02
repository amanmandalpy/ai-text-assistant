import os

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()


def get_ai_client():

    api_key = os.getenv("OPENAI_API_KEY")

    if not api_key:
        raise ValueError("OPENAI_API_KEY is not configured.")

    return OpenAI(
        api_key=api_key,
        timeout=30.0,
        max_retries=2,
    )
