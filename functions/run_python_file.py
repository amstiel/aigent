import os
import subprocess
import sys
from google.genai import types

from config import FILE_EXECUTION_TIMEOUT_IN_SECONDS

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Runs a Python file.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The path to the Python file to run, relative to the working directory.",
            ),
        },
    ),
)


def run_python_file(working_directory, file_path, args=[]):
    fullpath = os.path.join(working_directory, file_path)

    if not os.path.abspath(fullpath).startswith(os.path.abspath(working_directory)):
        return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'

    if not os.path.exists(os.path.abspath(fullpath)):
        return f'Error: File "{file_path}" not found.'

    if not os.path.abspath(fullpath).endswith(".py"):
        return f'Error: "{file_path}" is not a Python file.'

    result = ""

    try:
        completed_process = subprocess.run(
            args=[sys.executable, fullpath, *args],
            capture_output=True,
            timeout=FILE_EXECUTION_TIMEOUT_IN_SECONDS,
            text=True,
            check=False,
        )

        if completed_process.stdout:
            result += f"STDOUT: {completed_process.stdout}\n"

        if completed_process.stderr:
            result += f"STDERR: {completed_process.stderr}\n"

        if not completed_process.returncode == 0:
            result += f"Process exited with code {completed_process.returncode}\n"

        if len(result) == 0:
            result += "No output produced."
    except Exception as e:
        return f"Error: executing Python file: {e}"

    return result
