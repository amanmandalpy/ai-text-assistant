def generate_mock_response(user_text, action):

    if not user_text.strip():
        raise ValueError("Text cannot be empty.")

    if action == "summarize":

        return "MOCK SUMMARY: " + " ".join(user_text.split()[:15])

    elif action == "explain":

        return "MOCK EXPLANATION: " f"You asked to explain this text: {user_text}"

    elif action == "translate":

        return "MOCK TRANSLATION: " f"Translation requested for: {user_text}"

    else:

        raise ValueError("Invalid action.")
