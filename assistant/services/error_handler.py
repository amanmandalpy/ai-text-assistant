import openai


def get_error_message(error):

    if isinstance(error, openai.APITimeoutError):
        return "Request timed out. Please try again."

    elif isinstance(error, openai.APIConnectionError):
        return "Connection problem. Please try again."

    elif isinstance(error, openai.AuthenticationError):
        return "Authentication failed. Please check configuration."

    elif isinstance(error, openai.RateLimitError):
        return "Request limit reached. Please try later."

    elif isinstance(error, openai.APIStatusError):
        return "AI service returned an error."

    return "Something went wrong. Please try again."
