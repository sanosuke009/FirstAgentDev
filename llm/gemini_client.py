import os
import time
import random

from dotenv import load_dotenv
from google import genai
from google.genai import types
from google.genai.errors import ServerError
from pydantic import BaseModel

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

    # Standard text generation
    def generate(self, prompt: str) -> str:

        for attempt in range(3):

            try:
                response = self.client.models.generate_content(
                    model=self.model,
                    contents=prompt
                )

                return response.text or ""

            except ServerError as error:

                if error.code != 503 or attempt == 2:
                    raise

                delay = min(2 ** attempt, 8)
                delay += random.uniform(0, 1)

                print(f"Gemini unavailable. Retrying in {delay:.1f}s")

                time.sleep(delay)

    # Structured JSON generation
    def generate_structured(
        self,
        prompt: str,
        schema: type[BaseModel]
    ) -> BaseModel:

        for attempt in range(3):

            try:
                response = self.client.models.generate_content(
                    model=self.model,
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        response_mime_type="application/json",
                        response_json_schema=schema.model_json_schema()
                    )
                )

                if not response.text:
                    raise ValueError("Gemini returned an empty response")

                return schema.model_validate_json(response.text)

            except ServerError as error:

                if error.code != 503 or attempt == 2:
                    raise

                delay = min(2 ** attempt, 8)
                delay += random.uniform(0, 1)

                print(f"Gemini unavailable. Retrying in {delay:.1f}s")

                time.sleep(delay)