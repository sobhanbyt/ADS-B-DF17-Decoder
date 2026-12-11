import time

from decoder.cpr_decoder import extract_cpr, decode_global_airborne_cpr


class PositionManager:
    """Keep the latest even/odd airborne CPR frames for each ICAO address."""

    def __init__(self, max_age_seconds=10.0):
        self.aircraft_positions = {}
        self.max_age_seconds = float(max_age_seconds)

    def add_message(self, icao, me_binary, received_at=None):
        icao = str(icao).upper()
        if len(icao) != 6 or any(c not in "0123456789ABCDEF" for c in icao):
            raise ValueError("ICAO address must be six hexadecimal characters")

        cpr_data = extract_cpr(me_binary)
        timestamp = time.time() if received_at is None else float(received_at)

        aircraft = self.aircraft_positions.setdefault(
            icao, {"even": None, "odd": None}
        )

        frame = {"data": cpr_data, "timestamp": timestamp}
        key = "odd" if cpr_data["CPR Format"] == 1 else "even"
        aircraft[key] = frame

        return self.calculate_position(icao)

    def calculate_position(self, icao):
        aircraft = self.aircraft_positions.get(str(icao).upper())
        if not aircraft:
            return None

        even_frame = aircraft["even"]
        odd_frame = aircraft["odd"]

        if even_frame is None or odd_frame is None:
            return None

        difference = abs(even_frame["timestamp"] - odd_frame["timestamp"])
        if difference > self.max_age_seconds:
            return None

        use_odd = odd_frame["timestamp"] > even_frame["timestamp"]

        return decode_global_airborne_cpr(
            even_frame["data"], odd_frame["data"], use_odd=use_odd
        )
