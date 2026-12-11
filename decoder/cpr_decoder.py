import math

CPR_SCALE = 131072


def extract_cpr(me_binary):
    """Extract airborne CPR fields from barometric-position Type Codes 9-18."""
    if not isinstance(me_binary, str) or len(me_binary) != 56:
        raise ValueError("ME field must contain exactly 56 bits")

    if any(bit not in "01" for bit in me_binary):
        raise ValueError("ME field must contain only 0 and 1")

    type_code = int(me_binary[:5], 2)
    if not 9 <= type_code <= 18:
        raise ValueError("Airborne CPR extraction supports Type Codes 9-18 only")

    return {
        "Type Code": type_code,
        "CPR Format": int(me_binary[21], 2),  # 0=even, 1=odd
        "Latitude CPR": int(me_binary[22:39], 2),
        "Longitude CPR": int(me_binary[39:56], 2),
    }


def calculate_nl(latitude):
    """Return the number of longitude zones for a latitude."""
    lat = abs(float(latitude))

    if lat >= 87.0:
        return 1
    if lat == 0.0:
        return 59

    a = 1.0 - math.cos(math.pi / 30.0)
    denominator = math.cos(math.radians(lat)) ** 2
    argument = 1.0 - (a / denominator)
    argument = max(-1.0, min(1.0, argument))

    return max(1, math.floor(2.0 * math.pi / math.acos(argument)))


def decode_global_airborne_cpr(even_data, odd_data, use_odd=True):
    """
    Decode a global airborne position from a matched even/odd CPR pair.
    even_data and odd_data are dictionaries returned by extract_cpr().
    """
    for data, expected_format in ((even_data, 0), (odd_data, 1)):
        if data.get("CPR Format") != expected_format:
            raise ValueError("CPR pair must contain one even frame and one odd frame")
        for key in ("Latitude CPR", "Longitude CPR"):
            value = data.get(key)
            if not isinstance(value, int) or not 0 <= value < CPR_SCALE:
                raise ValueError(f"Invalid CPR field: {key}")

    y_even = even_data["Latitude CPR"] / CPR_SCALE
    x_even = even_data["Longitude CPR"] / CPR_SCALE
    y_odd = odd_data["Latitude CPR"] / CPR_SCALE
    x_odd = odd_data["Longitude CPR"] / CPR_SCALE

    j = math.floor(59 * y_even - 60 * y_odd + 0.5)

    lat_even = 6.0 * ((j % 60) + y_even)
    lat_odd = (360.0 / 59.0) * ((j % 59) + y_odd)

    if lat_even >= 270.0:
        lat_even -= 360.0
    if lat_odd >= 270.0:
        lat_odd -= 360.0

    if calculate_nl(lat_even) != calculate_nl(lat_odd):
        raise ValueError("Even/odd CPR frames resolve to different latitude zones")

    if use_odd:
        latitude = lat_odd
        ni = max(calculate_nl(latitude) - 1, 1)
        m = math.floor(x_even * (calculate_nl(lat_even) - 1)
                       - x_odd * calculate_nl(lat_even) + 0.5)
        longitude = (360.0 / ni) * ((m % ni) + x_odd)
    else:
        latitude = lat_even
        ni = max(calculate_nl(latitude), 1)
        m = math.floor(x_even * (calculate_nl(lat_even) - 1)
                       - x_odd * calculate_nl(lat_even) + 0.5)
        longitude = (360.0 / ni) * ((m % ni) + x_even)

    if longitude > 180.0:
        longitude -= 360.0

    if not (-90.0 <= latitude <= 90.0 and -180.0 <= longitude <= 180.0):
        raise ValueError("Decoded CPR position is outside valid geographic bounds")

    return {
        "Latitude": round(latitude, 6),
        "Longitude": round(longitude, 6),
    }
