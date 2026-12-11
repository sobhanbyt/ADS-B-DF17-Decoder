
from decoder.input_validator import validate_message
from decoder.hex_converter import hex_to_binary
from decoder.message_parser import parse_df17_message
from decoder.crc_validator import validate_crc
from decoder.type_code_decoder import decode_type_code
from decoder.callsign_decoder import decode_callsign
from decoder.altitude_decoder import decode_altitude
from decoder.velocity_decoder import decode_velocity
from decoder.position_manager import PositionManager
from decoder.aircraft_database import save_aircraft, load_aircraft
from decoder.file_input import read_messages


position_manager = PositionManager()


def process_message(message):

    # Step 1: Validate input
    is_valid, validation_result = validate_message(message)

    if not is_valid:
        print("Input error:", validation_result)
        return

    # Step 2: Convert HEX to binary
    binary_message = hex_to_binary(message)

    # Step 3: Parse DF17 message
    try:
        aircraft = parse_df17_message(binary_message)

    except (ValueError, TypeError) as error:
        print("Parsing error:", error)
        return

    # Step 4: Validate CRC
    if not validate_crc(binary_message):
        print("CRC error: parity does not match; message rejected.")
        return

    # Step 5: Decode Type Code
    me_binary = aircraft["ME"]
    type_data = decode_type_code(me_binary)

    type_code = type_data["Type Code"]
    icao = aircraft["ICAO"]

    print("\n" + "=" * 40)
    print("VALID DF17 ADS-B MESSAGE")
    print("=" * 40)

    print("DF:", aircraft["DF"])
    print("CA:", aircraft["CA"])
    print("ICAO:", icao)
    print("Type Code:", type_code)
    print("Category:", type_data["Category"])

    aircraft_info = {
        "Last Type Code": type_code,
        "Last Category": type_data["Category"],
    }

    # Step 6: Decode message data
    try:

        # Aircraft identification
        if 1 <= type_code <= 4:

            callsign = decode_callsign(me_binary)

            aircraft_info["Callsign"] = callsign

            print("Callsign:", callsign)

        # Airborne position
        elif 9 <= type_code <= 18:

            try:
                altitude = decode_altitude(me_binary)

                aircraft_info["Altitude (feet)"] = altitude

                print("Altitude:", altitude, "feet")

            except NotImplementedError as error:
                print("Altitude:", error)

            position = position_manager.add_message(
                icao,
                me_binary
            )

            if position is None:
                print("Position: waiting for a matching even/odd CPR frame")

            else:
                aircraft_info.update(position)

                print("Latitude:", position["Latitude"])
                print("Longitude:", position["Longitude"])

        # Airborne velocity
        elif type_code == 19:

            velocity = decode_velocity(me_binary)

            aircraft_info.update(velocity)

            print("\n--- VELOCITY INFORMATION ---")

            # Ground speed
            if velocity["Ground Speed"] is not None:
                print(
                    "Ground Speed:",
                    velocity["Ground Speed"],
                    "knots"
                )

            # Track
            if velocity["Track"] is not None:
                print(
                    "Track:",
                    velocity["Track"],
                    "degrees"
                )

            # Heading
            if velocity["Heading"] is not None:
                print(
                    "Heading:",
                    velocity["Heading"],
                    "degrees"
                )

            # Airspeed
            if velocity["Airspeed"] is not None:
                print(
                    velocity["Airspeed Type"] + ":",
                    velocity["Airspeed"],
                    "knots"
                )

            # Vertical rate
            if velocity["Vertical Rate"] is not None:

                vertical_rate = velocity["Vertical Rate"]

                if vertical_rate > 0:
                    direction = "Climbing"
                elif vertical_rate < 0:
                    direction = "Descending"
                else:
                    direction = "Level"

                print(
                    "Vertical Rate:",
                    vertical_rate,
                    "feet/min"
                )

                print("Vertical Movement:", direction)

                print(
                    "Vertical Rate Source:",
                    velocity["Vertical Rate Source"]
                )

        else:
            print(
                "Detailed decoding for this Type Code is not implemented."
            )

        # Step 7: Save decoded information
        save_aircraft(icao, aircraft_info)

        print("\nAircraft information saved.")

    except (ValueError, NotImplementedError) as error:
        print("Decoding error:", error)



def main():

    print("ADS-B DF17 DECODER")
    print("-" * 40)

    print("Stored aircraft:", len(load_aircraft()))

    while True:

        print("\nSelect Input Mode:")
        print("1. Manual Input")
        print("2. File Input")
        print("q. Quit")

        choice = input("\nYour choice: ").strip().lower()

        # Manual input
        if choice == "1":

            while True:

                message = input(
                    "\nEnter 28-character HEX message (q to return): "
                ).strip()

                if message.lower() == "q":
                    break

                process_message(message)

        # File input
        elif choice == "2":

            try:
                messages = read_messages()

                if not messages:
                    print("No messages found in file.")
                    continue

                print("\nMessages found:", len(messages))

                for line_number, message in messages:

                    print("\nProcessing line:", line_number)

                    process_message(message)

                print("\nFile processing completed.")

            except FileNotFoundError:
                print(
                    "File error: data/messages.txt was not found."
                )

            except OSError as error:
                print("File reading error:", error)

        # Quit
        elif choice == "q":

            print("Program terminated.")
            break

        else:
            print("Invalid choice. Please select 1, 2 or q.")


if __name__ == "__main__":
    main()


