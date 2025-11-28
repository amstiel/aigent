import os

from google.genai import types

from config import MAX_CHARACTERS_PER_FILE

schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Gets the content of a file.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The path to the file to read, relative to the working directory.",
            ),
        },
    ),
)


def get_file_content(working_directory, file_path):
    fullpath = os.path.join(working_directory, file_path)

    if not os.path.abspath(fullpath).startswith(os.path.abspath(working_directory)):
        return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'

    if not os.path.isfile(fullpath):
        return f'Error: File not found or is not a regular file: "{file_path}"'

    result = ""

    with open(fullpath, "r") as f:
        result = f.read(MAX_CHARACTERS_PER_FILE + 1)

    if len(result) > MAX_CHARACTERS_PER_FILE:
        result = result[:-1]
        result += f'\n[...File "{fullpath}" truncated at {MAX_CHARACTERS_PER_FILE} characters]'

    return result
