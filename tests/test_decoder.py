import unittest

from decoder.input_validator import validate_message
from decoder.hex_converter import hex_to_binary
from decoder.message_parser import parse_df17_message
from decoder.crc_validator import calculate_crc, validate_crc
from decoder.type_code_decoder import decode_type_code
from decoder.callsign_decoder import decode_callsign
from decoder.altitude_decoder import decode_altitude
from decoder.cpr_decoder import (
    extract_cpr,
    decode_global_airborne_cpr,
    calculate_nl
)
from decoder.position_manager import PositionManager
from decoder.cpr_decoder import (
    extract_cpr,
    decode_global_airborne_cpr,
    calculate_nl
)
from decoder.position_manager import PositionManager
from decoder.velocity_decoder import decode_velocity
from decoder.altitude_decoder import decode_altitude
from decoder.altitude_decoder import decode_altitude


CALLSIGN_FRAME = "8D4840D6202CC371C32CE0576098"
POSITION_FRAME = "8D40621D58C382D690C8AC2863A7"


class TestADSBDecoder(unittest.TestCase):

    def test_hex_validation(self):
        self.assertEqual(validate_message(CALLSIGN_FRAME)[0], True)
        self.assertEqual(validate_message("1234")[0], False)
        self.assertEqual(validate_message("Z" * 28)[0], False)

    def test_altitude_gillham_zero_feet(self):
    

        altitude_code = "001000001010"

        me_binary = "01001" + "000" + altitude_code + "0" * 36

        self.assertEqual(decode_altitude(me_binary), 0)


    def test_altitude_gillham_unavailable(self):
   

        altitude_code = "000000000000"

        me_binary = "01001" + "000" + altitude_code + "0" * 36

        self.assertIsNone(decode_altitude(me_binary))

    
    def test_velocity_subtype_1(self):
        me = (
            "10011" + "001" + "00000" +
            "0" + "0000001010" +
            "0" + "0000000101" +
            "000000000000000000000"
        )

        result = decode_velocity(me)

        self.assertEqual(result["Subtype"], 1)
        self.assertIsNotNone(result["Ground Speed"])
        self.assertIsNotNone(result["Track"])

    def test_velocity_subtype_2(self):
        me = (
            "10011" + "010" + "00000" +
            "0" + "0000001010" +
            "0" + "0000000101" +
            "000000000000000000000"
        )

        result = decode_velocity(me)

        self.assertEqual(result["Subtype"], 2)
        self.assertIsNotNone(result["Ground Speed"])

    def test_velocity_subtype_3(self):
        me = (
            "10011" + "011" + "00000" +
            "1" + "0010000000" +
            "0" + "0000010100" +
            "000000000000000000000"
        )

        result = decode_velocity(me)

        self.assertEqual(result["Subtype"], 3)
        self.assertIsNotNone(result["Heading"])
        self.assertIsNotNone(result["Airspeed"])

    def test_gillham_altitude(self):
        from decoder.altitude_decoder import _decode_gillham

        self.assertIsNone(_decode_gillham("000000000000"))
    


    def test_vertical_rate(self):
        me = (
            "10011" + "001" + "00000" +
            "0" + "0000001010" +
            "0" + "0000000101" +
            "0" + "0" + "000001010" +
            "0000000000"
        )

        result = decode_velocity(me)

        self.assertEqual(result["Vertical Rate"], 576)

    
    def test_file_input(self):
        from decoder.file_input import read_messages
        from tempfile import TemporaryDirectory
        from pathlib import Path

        with TemporaryDirectory() as temp_dir:

            file_path = Path(temp_dir) / "messages.txt"

            file_path.write_text(
                "8D40621D58C382D690C8AC2863A7\n"
                "\n"
                "8D4840D6202CC371C32CE0576098\n"
                "# This is a comment\n",
                encoding="utf-8"
            )

            messages = read_messages(file_path)

            self.assertEqual(len(messages), 2)

            self.assertEqual(
                messages[0],
                (1, "8D40621D58C382D690C8AC2863A7")
            )

            self.assertEqual(
                messages[1],
                (3, "8D4840D6202CC371C32CE0576098")
            )



    
    def test_cpr_extraction(self):
        even_hex = "8D40621D58C382D690C8AC2863A7"
        odd_hex = "8D40621D58C386435CC412692AD6"

        even_me = parse_df17_message(
            hex_to_binary(even_hex)
        )["ME"]

        odd_me = parse_df17_message(
            hex_to_binary(odd_hex)
        )["ME"]

        even = extract_cpr(even_me)
        odd = extract_cpr(odd_me)

        self.assertEqual(even["CPR Format"], 0)
        self.assertEqual(odd["CPR Format"], 1)

        self.assertEqual(even["Latitude CPR"], 93000)
        self.assertEqual(odd["Latitude CPR"], 74158)

    def test_global_cpr_position(self):
        even_hex = "8D40621D58C382D690C8AC2863A7"
        odd_hex = "8D40621D58C386435CC412692AD6"

        even_me = parse_df17_message(
            hex_to_binary(even_hex)
        )["ME"]

        odd_me = parse_df17_message(
            hex_to_binary(odd_hex)
        )["ME"]

        even = extract_cpr(even_me)
        odd = extract_cpr(odd_me)

        position = decode_global_airborne_cpr(
            even,
            odd,
            use_odd=False
        )

        self.assertAlmostEqual(
            position["Latitude"], 52.257202, places=5
        )

        self.assertAlmostEqual(
            position["Longitude"], 3.919373, places=5
        )

        def test_cpr_position_manager(self):
            even_hex = "8D40621D58C382D690C8AC2863A7"
            odd_hex = "8D40621D58C386435CC412692AD6"

            even_me = parse_df17_message(
                hex_to_binary(even_hex)
            )["ME"]

            odd_me = parse_df17_message(
                hex_to_binary(odd_hex)
            )["ME"]

            manager = PositionManager()

            first_result = manager.add_message(
                "40621D", even_me, received_at=100
            )

            self.assertIsNone(first_result)

            second_result = manager.add_message(
                "40621D", odd_me, received_at=102
            )

            self.assertIsNotNone(second_result)
            self.assertAlmostEqual(
                second_result["Latitude"], 52.265780, places=5
            )

    def test_calculate_nl(self):
        self.assertEqual(calculate_nl(0), 59)
        self.assertEqual(calculate_nl(87), 2)
        self.assertEqual(calculate_nl(88), 1)


    def test_hex_conversion_is_112_bits(self):
        binary = hex_to_binary(POSITION_FRAME)
        self.assertEqual(len(binary), 112)

    def test_df17_parser(self):
        parsed = parse_df17_message(hex_to_binary(POSITION_FRAME))
        self.assertEqual(parsed["DF"], 17)
        self.assertEqual(parsed["ICAO"], "40621D")
        self.assertEqual(len(parsed["ME"]), 56)

    def test_crc_known_frames(self):
        for frame in (CALLSIGN_FRAME, POSITION_FRAME):
            binary = hex_to_binary(frame)
            self.assertTrue(validate_crc(binary))
            self.assertEqual(calculate_crc(binary[:88]), int(frame[-6:], 16))

    def test_crc_detects_corruption(self):
        binary = hex_to_binary(POSITION_FRAME)
        corrupted = ("1" if binary[0] == "0" else "0") + binary[1:]
        self.assertFalse(validate_crc(corrupted))

    def test_callsign(self):
        parsed = parse_df17_message(hex_to_binary(CALLSIGN_FRAME))
        self.assertEqual(decode_type_code(parsed["ME"])["Type Code"], 4)
        self.assertEqual(decode_callsign(parsed["ME"]), "KLM1023")

    def test_altitude(self):
        parsed = parse_df17_message(hex_to_binary(POSITION_FRAME))
        self.assertEqual(decode_type_code(parsed["ME"])["Type Code"], 11)
        self.assertEqual(decode_altitude(parsed["ME"]), 38000)

    
    def test_cpr_extraction(self):
        even_parsed = parse_df17_message(hex_to_binary(POSITION_FRAME))
        odd_frame = "8D40621D58C386435CC412692AD6"
        odd_parsed = parse_df17_message(hex_to_binary(odd_frame))

        even = extract_cpr(even_parsed["ME"])
        odd = extract_cpr(odd_parsed["ME"])

        self.assertEqual(even["CPR Format"], 0)
        self.assertEqual(odd["CPR Format"], 1)
        self.assertEqual(even["Latitude CPR"], 93000)
        self.assertEqual(odd["Latitude CPR"], 74158)

    def test_global_cpr_position(self):
        even_parsed = parse_df17_message(hex_to_binary(POSITION_FRAME))
        odd_frame = "8D40621D58C386435CC412692AD6"
        odd_parsed = parse_df17_message(hex_to_binary(odd_frame))

        even = extract_cpr(even_parsed["ME"])
        odd = extract_cpr(odd_parsed["ME"])

        position = decode_global_airborne_cpr(
            even, odd, use_odd=False
        )

        self.assertEqual(position["Latitude"], 52.257202)
        self.assertEqual(position["Longitude"], 3.919373)

    def test_position_manager(self):
        odd_frame = "8D40621D58C386435CC412692AD6"

        even_me = parse_df17_message(
            hex_to_binary(POSITION_FRAME)
        )["ME"]

        odd_me = parse_df17_message(
            hex_to_binary(odd_frame)
        )["ME"]

        manager = PositionManager()

        first = manager.add_message(
            "40621D", even_me, received_at=100
        )
        self.assertIsNone(first)

        second = manager.add_message(
            "40621D", odd_me, received_at=101
        )

        self.assertEqual(second["Latitude"], 52.265780)
        self.assertEqual(second["Longitude"], 3.938913)

    def test_calculate_nl(self):
        self.assertEqual(calculate_nl(0), 59)
        self.assertEqual(calculate_nl(52.2572), 36)
        self.assertEqual(calculate_nl(86.9), 2)
        self.assertEqual(calculate_nl(87), 1)
        self.assertEqual(calculate_nl(88), 1)

    



if __name__ == "__main__":
    unittest.main()
