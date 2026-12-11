
def _gray_to_binary(value):
    """Convert Gray code to binary."""
    value ^= value >> 8
    value ^= value >> 4
    value ^= value >> 2
    value ^= value >> 1
    return value


def _decode_gillham(altitude_code):
    """
    Decode a 12-bit ADS-B Gillham altitude field (Q=0).
    Returns altitude in feet, or None for invalid codes.
    """

    # Insert the missing M bit (M=0) after A4.
    ac_bits = altitude_code[:6] + "0" + altitude_code[6:]

    # 13-bit layout:
    # C1 A1 C2 A2 C4 A4 M B1 Q B2 D2 B4 D4

    bits = [int(bit) for bit in ac_bits]

    c1, a1 = bits[0], bits[1]
    c2, a2 = bits[2], bits[3]
    c4, a4 = bits[4], bits[5]

    b1 = bits[7]

    b2, d2 = bits[9], bits[10]
    b4, d4 = bits[11], bits[12]

    # Rearrange the Gillham bits.
    gray_500 = (
        (d2 << 7)
        | (d4 << 6)
        | (a1 << 5)
        | (a2 << 4)
        | (a4 << 3)
        | (b1 << 2)
        | (b2 << 1)
        | b4
    )

    gray_100 = (
        (c1 << 2)
        | (c2 << 1)
        | c4
    )

    n500 = _gray_to_binary(gray_500)
    n100 = _gray_to_binary(gray_100)

    # Invalid 100-foot Gray code values.
    if n100 in (0, 5, 6):
        return None

    if n100 == 7:
        n100 = 5

    # The 100-foot sequence reverses on odd 500-foot counts.
    if n500 % 2:
        n100 = 6 - n100

    altitude = n500 * 500 + n100 * 100 - 1300

    return altitude


def decode_altitude(me_binary):
    """
    Decode barometric altitude from airborne position TC 9-18.

    Q=1: 25-foot encoding.
    Q=0: Gillham encoding.
    """

    if not isinstance(me_binary, str) or len(me_binary) != 56:
        raise ValueError("ME field must contain exactly 56 bits")

    if any(bit not in "01" for bit in me_binary):
        raise ValueError("ME field must contain only 0 and 1")

    type_code = int(me_binary[:5], 2)

    if not 9 <= type_code <= 18:
        raise ValueError(
            "Barometric altitude decoder supports Type Codes 9-18 only"
        )

    altitude_code = me_binary[8:20]

    # All zeros means altitude is unavailable.
    if altitude_code == "000000000000":
        return None

    q_bit = altitude_code[7]

    # Q=1: 25-foot increments.
    if q_bit == "1":
        n = int(
            altitude_code[:7] + altitude_code[8:],
            2
        )

        return (n * 25) - 1000

    # Q=0: Gillham encoding.
    return _decode_gillham(altitude_code)
