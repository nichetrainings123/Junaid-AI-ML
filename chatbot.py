"""A simple command-line chatbot powered by OpenAI."""

from getpass import getpass
import os
from pathlib import Path

from openai import APIError, AzureOpenAI


AZURE_ENDPOINT = "https://suyashinbox-0068-resource.cognitiveservices.azure.com/"
DEPLOYMENT = "gpt-5.4-mini"
API_VERSION = "2025-04-01-preview"


def main() -> None:
    key_file = Path(__file__).with_name("api_key.txt")
    file_key = key_file.read_text(encoding="utf-8").strip() if key_file.exists() else ""
    if file_key == "PASTE_NEW_AZURE_OPENAI_KEY_HERE":
        file_key = ""
    api_key = (
        file_key
        or os.getenv("AZURE_OPENAI_API_KEY")
        or getpass("Azure OpenAI API key: ")
    )
    if not api_key:
        raise SystemExit("An Azure OpenAI API key is required.")

    client = AzureOpenAI(
        api_version=API_VERSION,
        azure_endpoint=AZURE_ENDPOINT,
        api_key=api_key,
    )
    messages = [
        {"role": "system", "content": "You are a helpful assistant."},
    ]

    print("Chatbot ready. Type /quit to exit.")
    while True:
        try:
            user_input = input("You: ").strip()
        except EOFError:
            print()
            break

        if user_input.lower() in {"/quit", "/exit"}:
            break
        if not user_input:
            continue

        messages.append({"role": "user", "content": user_input})
        try:
            response = client.responses.create(
                model=DEPLOYMENT,
                input=messages,
                max_output_tokens=16384,
            )
            reply = response.output_text
            if not reply:
                raise RuntimeError("The API returned an empty response.")
        except APIError as error:
            messages.pop()
            print(f"OpenAI API error: {error}")
            continue
        except RuntimeError as error:
            messages.pop()
            print(f"Chatbot error: {error}")
            continue

        messages.append({"role": "assistant", "content": reply})
        print(f"Bot: {reply}")


if __name__ == "__main__":
    main()