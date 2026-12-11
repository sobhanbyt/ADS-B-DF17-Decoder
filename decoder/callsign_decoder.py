_CHARSET = "#ABCDEFGHIJKLMNOPQRSTUVWXYZ#####_###############0123456789######"


def decode_callsign(me_binary):
    """Decode the eight 6-bit identification characters in TC 1-4."""
    if not isinstance(me_binary, str) or len(me_binary) != 56:
        raise ValueError("ME field must contain exactly 56 bits")

    if any(bit not in "01" for bit in me_binary):
        raise ValueError("ME field must contain only 0 and 1")

    type_code = int(me_binary[:5], 2)
    if not 1 <= type_code <= 4:
        raise ValueError("Callsign is available only in Type Codes 1 through 4")

    chars = []
    for start in range(8, 56, 6):
        code = int(me_binary[start:start + 6], 2)
        char = _CHARSET[code]
        chars.append(" " if char == "_" else char)

    return "".join(chars).strip()
