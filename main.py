import os
import sys

from dotenv import load_dotenv
from google import genai
from google.genai import types

from call_function import call_function
from config import MAX_AGENT_ITERATIONS
from functions.available_functions import available_functions

load_dotenv()

api_key = os.environ.get("GEMINI_API_KEY")
client = genai.Client(api_key=api_key)

system_prompt = """
You are a helpful AI coding agent

When a user asks a question or makes a request, make a function call plan. You can perform the following operations:

- List files and directories
- Read file contents
- Write to files
- Execute Python files

All paths you provide should be relative to the working directory. You do not need to specify the working directory in your function calls as it is automatically injected for security reasons.

If function calls has optional parameters, only provide them if necessary.

If user mentions calculator - check ./calculator directory for relevant files.
"""


def main():
    if len(sys.argv) < 2:
        print("Error: Please provide a prompt")
        sys.exit(1)

    is_verbose = False

    if "--verbose" in sys.argv:
        is_verbose = True
        sys.argv.remove("--verbose")

    prompt = sys.argv[1]
    iterations = 0

    messages = [
        types.Content(role="user", parts=[types.Part(text=prompt)]),
    ]

    while iterations < MAX_AGENT_ITERATIONS:
        try:
            response = client.models.generate_content(
                model="gemini-2.0-flash-001",
                contents=messages,
                config=types.GenerateContentConfig(
                    system_instruction=system_prompt, tools=[available_functions]
                ),
            )

            for candidate in (
                response.candidates if response.candidates is not None else []
            ):
                if is_verbose:
                    print(f"Found candidate: {candidate.content}")

                if candidate.content is not None:
                    messages.append(candidate.content)

            if response.function_calls is not None:
                call_results = []

                for function_call in response.function_calls:
                    call_result = call_function(function_call, is_verbose)

                    if call_result.parts is None:
                        raise Exception(
                            f"Error: function {function_call.name}({function_call.args}) cannot be called"
                        )

                    function_response = call_result.parts[0].function_response

                    if function_response is None:
                        raise Exception(
                            f"Error: function {function_call.name}({function_call.args}) has no response"
                        )

                    if is_verbose:
                        print(f"-> {function_response.response}")

                    call_results.append(call_result)

                for call_result in call_results:
                    messages.append(
                        types.Content(
                            role="user",
                            parts=call_result.parts,
                        )
                    )

            elif response.text is not None:
                print(response.text)
                break

            if (response.usage_metadata is not None) and is_verbose:
                print("\n")
                print(f"User prompt: {prompt}")
                print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
                print(
                    f"Response tokens: {response.usage_metadata.candidates_token_count}"
                )
                print(f"Iteration: {iterations}")
        except Exception as e:
            print(f"Error during generation: {e}")
            sys.exit(1)

        iterations += 1


if __name__ == "__main__":
    main()
