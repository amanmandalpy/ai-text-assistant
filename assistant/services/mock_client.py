from types import SimpleNamespace


class MockResponses:

    def create(self, model, instructions, input):

        print("Mock API called!")
        print("Model:", model)
        print("Instructions:", instructions)
        print("Input:", input)

        return SimpleNamespace(
            output_text=("MOCK AI RESPONSE: " f"I received your request: {input}")
        )


class MockAIClient:

    def __init__(self):
        self.responses = MockResponses()
