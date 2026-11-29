from .prompt_builder import build_prompt


def generate_ai_response(client, user_text, action, model):
    """
    Send prepared instructions and input through the Responses API client.
    """
    prompt_data = build_prompt(user_text, action)

    response = client.responses.create(
        model=model,
        instructions=prompt_data["instructions"],
        input=prompt_data["input"],
    )
    return response.output_text
    # user_text = user_text.strip()

    # if not user_text:
    #     raise ValueError("Text cannot be empty")

    # if action == "summarize":
    #     words = user_text.split()

    #     summary = " ".join(words[:15])

    #     return f"MOCK SUMMARY: {summary}"

    # elif action == "explain":
    #     return "MOCK EXPLANATION: " f"You asked to explain this text: {user_text}"
    # else:
    #     raise ValueError("Unsupported action.")
