import os
import sys
from google import genai
from dotenv import load_dotenv
from google.genai import types


load_dotenv()


api_key = os.environ.get("GEMINI_API_KEY")

client = genai.Client(api_key=api_key)

is_verbose = False


def main():
    if len(sys.argv) < 2:
        print("Error: Please provide a prompt")
        sys.exit(1)

    if "--verbose" in sys.argv:
        global is_verbose
        is_verbose = True
        sys.argv.remove("--verbose")

    prompt = sys.argv[1]

    messages = [
        types.Content(role="user", parts=[types.Part(text=prompt)]),
    ]

    response = client.models.generate_content(
        model="gemini-2.0-flash-001",
        contents=messages,
    )

    print(response.text)

    if (response.usage_metadata is not None) and is_verbose:
        print("\n")
        print(f"User prompt: {prompt}")
        print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
        print(f"Response tokens: {response.usage_metadata.candidates_token_count}")


if __name__ == "__main__":
    main()
