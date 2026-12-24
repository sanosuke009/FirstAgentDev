from llm.gemini_client import GeminiClient


def main():
    client = GeminiClient()

    response = client.generate(
        "List three components of a Java Spring Boot REST API."
    )

    print("Gemini Response:")
    print(response)


if __name__ == "__main__":
    main()