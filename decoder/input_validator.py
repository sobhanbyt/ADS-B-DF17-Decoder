def validate_message(message):
    """Validate the textual format of a 112-bit Mode S frame (28 hex chars)."""
    if not isinstance(message, str):
        return False, "Message must be a string"

    message = message.strip().upper()

    if len(message) != 28:
        return False, "Message must contain exactly 28 hexadecimal characters"

    allowed = "0123456789ABCDEF"
    if any(char not in allowed for char in message):
        return False, "Message contains a non-hexadecimal character"

    return True, "HEX format is valid"
