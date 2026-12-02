import json
from types import SimpleNamespace
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError


class LocalAIClient:

    def __init__(self):
        self.base_url = "http://localhost:11434"

    class Responses:

        def __init__(self, base_url):
            self.base_url = base_url

        def create(self, model, instructions, input):
            payload = {
                "model": model,
                "messages": [
                    {"role": "system", "content": instructions},
                    {"role": "user", "content": input},
                ],
                "stream": False,
                "options": {"temperature": 0.1},
            }

            request = Request(
                f"{self.base_url}/api/chat",
                data=json.dumps(payload).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )

            try:
                with urlopen(request, timeout=120) as response:
                    data = json.loads(response.read().decode("utf-8"))

                output_text = data.get("message", {}).get("content", "")

                return SimpleNamespace(output_text=output_text)

            except (HTTPError, URLError, TimeoutError) as error:
                raise RuntimeError(f"Local AI service error: {error}") from error

    @property
    def responses(self):
        return self.Responses(self.base_url)
