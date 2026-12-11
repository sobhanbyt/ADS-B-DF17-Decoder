def decode_type_code(me_binary):
    if not isinstance(me_binary, str) or len(me_binary) != 56:
        raise ValueError("ME field must contain exactly 56 bits")

    if any(bit not in "01" for bit in me_binary):
        raise ValueError("ME field must contain only 0 and 1")

    type_code = int(me_binary[:5], 2)

    if 1 <= type_code <= 4:
        category = "Aircraft Identification"
    elif 5 <= type_code <= 8:
        category = "Surface Position"
    elif 9 <= type_code <= 18:
        category = "Airborne Position (barometric altitude)"
    elif type_code == 19:
        category = "Airborne Velocity"
    elif 20 <= type_code <= 22:
        category = "Airborne Position (GNSS height)"
    elif type_code == 28:
        category = "Aircraft Status"
    elif type_code == 29:
        category = "Target State and Status"
    elif type_code == 31:
        category = "Aircraft Operational Status"
    else:
        category = "Other or Reserved Type Code"

    return {"Type Code": type_code, "Category": category}
