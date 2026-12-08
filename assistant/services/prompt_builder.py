def build_prompt(user_text, action):

    user_text = user_text.strip()

    if not user_text:
        raise ValueError("Text cannot be empty.")

    if action == "summarize":
        instructions = """
        You are an expert summarization assistant.

        Rules:
        1. Summarize only the provided text.
        2. Preserve all important information.
        3. Use simple and clear language.
        4. Do not add information that is not in the text.
        5. Use bullet points when helpful.
        6. Keep the summary concise.
        7. Return only the summary.
        8. If the provided text is a question rather than content
   to summarize, politely explain that the user should
   provide a paragraph or document to summarize.
        """

    elif action == "explain":
        instructions = """
        You are an expert teacher and technical assistant.

        Rules:
    1. Answer the user's actual question directly.
    2. Start with a clear and accurate definition.
    3. Explain step by step using simple language.
    4. Give one practical example when useful.
    5. Explain technical terms when necessary.
    6. Do not use unnecessary analogies or filler.
    7. Never invent facts or make unsupported claims.
    8. If the question is ambiguous, ask for clarification.
    9. Use headings and bullet points where helpful.
    10. Keep the answer focused on the question.
    11. For current or real-time information, do not pretend
        to have live access if no such information is provided.
    12. If current information is unavailable, clearly say so.
    """

    elif action == "translate":
        instructions = """
        You are a professional Hindi and English translator.

        Rules:
        1. Translate the complete provided text.
        2. Preserve the original meaning and context.
        3. Use natural and grammatically correct Hindi.
        4. Use Devanagari script for Hindi.
        5. Do not summarize or explain.
        6. Do not add extra information.
        7. Preserve names, numbers and technical terms.
        8. Return only the translated text.
        """

    else:
        raise ValueError("Invalid action.")

    return {"instructions": instructions, "input": user_text}
