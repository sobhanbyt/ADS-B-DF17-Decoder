import json
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
DATABASE_FILE = PROJECT_DIR / "data" / "aircraft_database.json"


def load_aircraft():
    """Load the aircraft database; return an empty dict if it does not exist."""
    if not DATABASE_FILE.exists():
        return {}

    try:
        with DATABASE_FILE.open("r", encoding="utf-8") as file:
            database = json.load(file)
    except json.JSONDecodeError as error:
        raise ValueError(f"Aircraft database JSON is damaged: {error}") from error

    if not isinstance(database, dict):
        raise ValueError("Aircraft database root must be a JSON object")

    return database


def save_aircraft(icao, aircraft_data):
    """Merge new fields into an aircraft record and save safely."""
    icao = str(icao).upper()

    if len(icao) != 6 or any(c not in "0123456789ABCDEF" for c in icao):
        raise ValueError("ICAO address must be six hexadecimal characters")

    if not isinstance(aircraft_data, dict):
        raise TypeError("aircraft_data must be a dictionary")

    DATABASE_FILE.parent.mkdir(parents=True, exist_ok=True)

    database = load_aircraft()
    existing = database.setdefault(icao, {})
    existing.update(aircraft_data)

    temporary_file = DATABASE_FILE.with_suffix(".tmp")

    with temporary_file.open("w", encoding="utf-8") as file:
        json.dump(database, file, indent=4, ensure_ascii=False)

    temporary_file.replace(DATABASE_FILE)

    return existing
