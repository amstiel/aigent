import os
from config import MAX_CHARACTERS_PER_FILE


def get_files_info(working_directory, directory="."):
    fullpath = os.path.join(working_directory, directory)

    if not os.path.abspath(fullpath).startswith(os.path.abspath(working_directory)):
        return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'

    if not os.path.isdir(fullpath):
        return f'Error: "{directory}" is not a directory'

    result = ""

    for item in os.listdir(fullpath):
        if item == "__pycache__":
            continue
        item_fullpath = os.path.join(fullpath, item)
        result += f"- {item}: file_size={os.path.getsize(item_fullpath)} bytes, is_dir={os.path.isdir(item_fullpath)}\n"

    return result
