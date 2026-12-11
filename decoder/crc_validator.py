POLYNOMIAL = 0xFFF409
FRAME_BITS = 112
DATA_BITS = 88


def calculate_crc(binary_data):
    """
    Calculate the 24-bit Mode S CRC remainder for the first 88 data bits.
    The input may be 88 bits or a complete 112-bit frame; parity is ignored.
    """
    if not isinstance(binary_data, str):
        raise TypeError("Binary data must be a string")

    if len(binary_data) == FRAME_BITS:
        binary_data = binary_data[:DATA_BITS]

    if len(binary_data) != DATA_BITS:
        raise ValueError("CRC calculation requires 88 data bits or a 112-bit frame")

    if any(bit not in "01" for bit in binary_data):
        raise ValueError("CRC input must contain only 0 and 1")

    remainder = int(binary_data, 2) << 24

    for bit_position in range(111, 23, -1):
        if remainder & (1 << bit_position):
            remainder ^= POLYNOMIAL << (bit_position - 24)

    return remainder & 0xFFFFFF


def validate_crc(binary_message):
    """Return True when the calculated DF17 CRC matches received parity."""
    if not isinstance(binary_message, str) or len(binary_message) != FRAME_BITS:
        raise ValueError("CRC validation requires exactly 112 bits")

    if any(bit not in "01" for bit in binary_message):
        raise ValueError("CRC input must contain only 0 and 1")

    calculated = calculate_crc(binary_message[:DATA_BITS])
    received = int(binary_message[DATA_BITS:], 2)
    return calculated == received
