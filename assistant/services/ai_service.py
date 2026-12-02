from .prompt_builder import build_prompt


def generate_ai_response(client, user_text, action, model):

    prompt_data = build_prompt(user_text, action)

    response = client.responses.create(
        model=model,
        instructions=prompt_data["instructions"],
        input=prompt_data["input"],
    )

    output_text = response.output_text

    if not output_text:
        raise ValueError("AI returned an empty response.")

    return output_text
