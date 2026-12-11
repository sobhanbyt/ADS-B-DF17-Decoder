def hex_to_binary(hex_message):
    """Convert each hexadecimal digit to exactly four binary bits."""
    if not isinstance(hex_message, str):
        raise TypeError("HEX message must be a string")

    hex_message = hex_message.strip().upper()

    if len(hex_message) != 28:
        raise ValueError("HEX message must contain exactly 28 characters")

    try:
        return "".join(format(int(char, 16), "04b") for char in hex_message)
    except ValueError as error:
        raise ValueError("Message contains an invalid hexadecimal character") from error
