import os
import time
import random

from dotenv import load_dotenv
from google import genai
from google.genai.errors import ServerError

load_dotenv()


class GeminiClient:

    def __init__(self):
        api_key = os.getenv("GEMINI_API_KEY")

        if not api_key:
            raise ValueError("GEMINI_API_KEY is missing")

        self.client = genai.Client(api_key=api_key)

        self.model = os.getenv(
            "GEMINI_MODEL",
            "gemini-3.1-flash-lite"
        )

    def generate(self, prompt: str) -> str:

        max_attempts = 3

        for attempt in range(max_attempts):

            try:
                response = self.client.models.generate_content(
                    model=self.model,
                    contents=prompt
                )

                return response.text or ""

            except ServerError as error:

                if error.code != 503:
                    raise

                if attempt == max_attempts - 1:
                    raise

                delay = min(2 ** attempt, 8)
                delay += random.uniform(0, 1)

                print(
                    f"Gemini unavailable (503). "
                    f"Retrying after {delay:.1f} seconds."
                )

                time.sleep(delay)