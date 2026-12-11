
from pathlib import Path


def read_messages(file_path=None):
    """
    Read ADS-B hexadecimal messages from a text file.

    Returns:
        A list of tuples:
        (line_number, message)
    """

    # Default path: project_root/data/messages.txt
    if file_path is None:
        project_root = Path(__file__).resolve().parent.parent
        file_path = project_root / "data" / "messages.txt"

    messages = []

    with open(file_path, "r", encoding="utf-8") as file:

        for line_number, line in enumerate(file, start=1):

            message = line.strip().upper()

            # Ignore empty lines and comment lines
            if not message or message.startswith("#"):
                continue

            messages.append((line_number, message))

    return messages
