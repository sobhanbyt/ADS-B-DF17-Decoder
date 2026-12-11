def parse_df17_message(binary_message):
    """Extract the common fields of an ADS-B Extended Squitter DF17 frame."""
    if not isinstance(binary_message, str):
        raise TypeError("Binary message must be a string")

    if len(binary_message) != 112:
        raise ValueError("Message must contain exactly 112 bits")

    if any(bit not in "01" for bit in binary_message):
        raise ValueError("Message must contain only 0 and 1")

    df = int(binary_message[0:5], 2)
    if df != 17:
        raise ValueError(f"Unsupported Downlink Format: DF{df}; this project currently supports DF17 only")

    ca = int(binary_message[5:8], 2)
    icao = f"{int(binary_message[8:32], 2):06X}"
    me = binary_message[32:88]
    parity = int(binary_message[88:112], 2)

    return {
        "DF": df,
        "CA": ca,
        "ICAO": icao,
        "ME": me,
        "Parity": f"{parity:06X}",
    }
