#!/usr/bin/env python3
"""
One-time migration: convert translations_new_id.json from flat strings
to structured objects with example sentence fields.

Before:  {"1": "to, at, in (preposition)", ...}
After:   {"1": {"english": "to, at, in (preposition)", "example_it": "", "example_en": ""}, ...}
"""

import json
from pathlib import Path

TRANS_PATH = Path(__file__).parent.parent / "data" / "translations_new_id.json"


def main() -> None:
    with open(TRANS_PATH, encoding="utf-8") as f:
        translations = json.load(f)

    migrated = {}
    already_migrated = 0

    for key, value in translations.items():
        if isinstance(value, dict):
            migrated[key] = value
            already_migrated += 1
        else:
            migrated[key] = {
                "english": value,
                "example_it": "",
                "example_en": "",
            }

    with open(TRANS_PATH, "w", encoding="utf-8") as f:
        json.dump(migrated, f, indent=2, ensure_ascii=False)

    total = len(migrated)
    converted = total - already_migrated
    print(f"Migrated {converted} entries ({already_migrated} already in new format)")
    print(f"Total: {total} entries in {TRANS_PATH}")


if __name__ == "__main__":
    main()
