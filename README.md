# ADS-B DF17 Decoder

A Python-based ADS-B (Automatic Dependent Surveillance–Broadcast) decoder for Mode S Extended Squitter (1090ES) DF17 messages.

## Overview

This project decodes ADS-B messages transmitted by aircraft on 1090 MHz. It is developed using Python and standard library modules, without relying on third-party ADS-B decoding packages.

The project is designed with a modular architecture to make the decoding process easier to understand, test, and extend.

## Features

- HEX message validation
- HEX to 112-bit binary conversion
- DF17 message parsing
- CRC validation and corrupted-message rejection
- Aircraft ICAO address extraction
- Aircraft callsign decoding (Type Codes 1–4)
- Barometric altitude decoding (Q=1 and Gillham Q=0)
- Airborne velocity decoding (Type Code 19, Subtypes 1–4)
- Airborne position decoding using CPR
- Even/Odd CPR frame management
- Aircraft information storage using JSON
- Manual message input
- Batch message processing from text files
- Automated unit tests

## Project Structure

```text
ADS_B_PROJECT/
├── main.py
├── README.md
├── decoder/
│   ├── __init__.py
│   ├── input_validator.py
│   ├── hex_converter.py
│   ├── message_parser.py
│   ├── crc_validator.py
│   ├── type_code_decoder.py
│   ├── callsign_decoder.py
│   ├── altitude_decoder.py
│   ├── velocity_decoder.py
│   ├── cpr_decoder.py
│   ├── position_manager.py
│   ├── aircraft_database.py
│   └── file_input.py
├── tests/
│   ├── __init__.py
│   └── test_decoder.py
└── data/
    ├── messages.txt
    └── aircraft_database.json
```

## Requirements

- Python 3.10 or newer
- No third-party Python packages required

## Installation

Clone the repository:

```bash
git clone https://github.com/sobhanbyt/ADS-B-DF17-Decoder.git
```

Enter the project directory:

```bash
cd ADS_B_PROJECT
```

## Usage

Run the application:

```bash
python main.py
```

Choose one of the available input modes:

1. Manual Input: Enter an ADS-B HEX message manually.
2. File Input: Read multiple messages from `data/messages.txt`.
3. Quit: Exit the application.

### File Input

Add one 28-character hexadecimal ADS-B message per line in:

```text
data/messages.txt
```

Example:

```text
8D40621D58C382D690C8AC2863A7
8D4840D6202CC371C32CE0576098
8D40621D58C386435CC412692AD6
```

Empty lines and lines beginning with `#` are ignored.

## Running Tests

Run the automated test suite:

```bash
python -m unittest discover -s tests -v
```

## Data Storage

Decoded aircraft information is stored locally in:

```text
data/aircraft_database.json
```

The database uses ICAO addresses as aircraft identifiers.

## Current Limitations

- The current parser focuses on DF17 messages.
- Only selected ADS-B Type Codes are decoded.
- Velocity decoding supports Subtypes 1–4.
- Position decoding currently focuses on airborne global CPR.
- File input accepts hexadecimal messages, not raw SDR samples.
- Live receiver integration is not implemented.
- This project is an educational and experimental decoder, not a certified aviation surveillance system.

## Future Development

- RTL-SDR receiver integration
- Live 1090 MHz message processing
- Additional ADS-B Type Code support
- Improved error handling and logging
- More integration tests
- Enhanced aircraft tracking and visualization

## License

Choose a license before public distribution. No license is implied by this repository unless one is added.

## Author

Developed as a Python and aviation technology learning project.
