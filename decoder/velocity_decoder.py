
import math


def decode_velocity(me_binary):
    """
    Decode ADS-B Type Code 19 airborne velocity messages.

    Supported:
    - Subtype 1: Ground speed, 1-knot scale
    - Subtype 2: Ground speed, 4-knot scale
    - Subtype 3: Airspeed and heading, 1-knot scale
    - Subtype 4: Airspeed and heading, 4-knot scale
    - Vertical rate: Subtypes 1 to 4
    """

    if not isinstance(me_binary, str) or len(me_binary) != 56:
        raise ValueError("ME field must contain exactly 56 bits")

    if any(bit not in "01" for bit in me_binary):
        raise ValueError("ME field must contain only 0 and 1")

    type_code = int(me_binary[0:5], 2)

    if type_code != 19:
        raise ValueError("This is not a Type Code 19 velocity message")

    subtype = int(me_binary[5:8], 2)

    if subtype not in (1, 2, 3, 4):
        raise NotImplementedError(
            "Only velocity subtypes 1, 2, 3 and 4 are supported"
        )

    result = {
        "Subtype": subtype,
        "East-West Speed": None,
        "North-South Speed": None,
        "Ground Speed": None,
        "Track": None,
        "Heading": None,
        "Airspeed": None,
        "Airspeed Type": None,
        "Vertical Rate": None,
        "Vertical Rate Source": None,
    }

    # Ground speed: Subtype 1 and 2
    if subtype in (1, 2):

        ew_sign = int(me_binary[13], 2)
        ew_raw = int(me_binary[14:24], 2)

        ns_sign = int(me_binary[24], 2)
        ns_raw = int(me_binary[25:35], 2)

        factor = 4 if subtype == 2 else 1

        v_ew = None
        v_ns = None

        # East-West component
        if ew_raw != 0:
            v_ew = (ew_raw - 1) * factor

            if ew_sign:
                v_ew = -v_ew

        # North-South component
        if ns_raw != 0:
            v_ns = (ns_raw - 1) * factor

            if ns_sign:
                v_ns = -v_ns

        result["East-West Speed"] = v_ew
        result["North-South Speed"] = v_ns

        # Calculate ground speed and track
        # only when both components are available
        if v_ew is not None and v_ns is not None:

            speed = math.hypot(v_ew, v_ns)

            track = math.degrees(
                math.atan2(v_ew, v_ns)
            ) % 360

            result["Ground Speed"] = round(speed, 2)
            result["Track"] = round(track, 2)

    # Airspeed and heading: Subtype 3 and 4
    else:

        heading_status = int(me_binary[13], 2)
        heading_raw = int(me_binary[14:24], 2)

        airspeed_type = int(me_binary[24], 2)
        airspeed_raw = int(me_binary[25:35], 2)

        # Heading is valid whenever its status bit is 1
        if heading_status:
            heading = heading_raw * 360 / 1024
            result["Heading"] = round(heading, 2)

        # Airspeed
        if airspeed_raw != 0:

            factor = 4 if subtype == 4 else 1
            airspeed = (airspeed_raw - 1) * factor

            result["Airspeed"] = airspeed

            result["Airspeed Type"] = (
                "TAS" if airspeed_type else "IAS"
            )

    # Vertical rate: all supported subtypes

    vertical_rate_source = int(me_binary[35], 2)
    vertical_rate_sign = int(me_binary[36], 2)
    vertical_rate_raw = int(me_binary[37:46], 2)

    if vertical_rate_raw != 0:

        vertical_rate = (vertical_rate_raw - 1) * 64

        if vertical_rate_sign:
            vertical_rate = -vertical_rate

        result["Vertical Rate"] = vertical_rate

        # 0 = GNSS, 1 = Barometric
        result["Vertical Rate Source"] = (
            "Barometric" if vertical_rate_source else "GNSS"
        )

    result["Message"] = "Velocity decoded"

    return result
