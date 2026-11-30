import csv
import json
import os

INPUT_FILE = os.path.join("data", "drivers.csv")
OUTPUT_FILE = os.path.join("submission", "drivers.json")
FIELDS = ["driverId", "name", "certified", "wage-plan"]


def main():

    with open(INPUT_FILE, "r", encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)
        records = [{field: row[field] for field in FIELDS} for row in reader]

    os.makedirs(os.path.dirname(OUTPUT_FILE), exist_ok=True)
    with open(OUTPUT_FILE, "w", encoding="utf-8") as file:
        json.dump(records, file, indent=4, ensure_ascii=False)


if __name__ == "__main__":
    main()
