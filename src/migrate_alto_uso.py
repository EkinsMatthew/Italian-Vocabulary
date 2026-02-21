#!/usr/bin/env python3
"""
Migrate Alto Uso translations from the alto_uso branch (old Row IDs, flat strings)
into translations_new_id.json (new sequential IDs, structured dicts).

Steps:
1. Load old translations from alto_uso branch via git show
2. Build Row → (Tipo, Parola, Significato) map from deprecated CSV
3. Build (Tipo, Parola, Significato) → New_ID map from current CSV
4. For each Alto Uso translation: map old Row → New_ID, convert to structured format
5. Skip Fondamentale entries (already have translations + examples)
6. Write updated translations_new_id.json

Usage:
    uv run python src/migrate_alto_uso.py
"""

import csv
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).parent.parent
OLD_CSV = ROOT / "_deprecated" / "Nuovo Vocabolario di Base - Main.csv"
NEW_CSV = ROOT / "data" / "nuovo_vocabolatio_di_base-New_ID.csv"
TRANS_PATH = ROOT / "data" / "translations_new_id.json"
DECISIONS_PATH = ROOT / "data" / "homograph_decisions.json"


def load_old_translations() -> dict[str, str]:
    """Load translations from alto_uso branch via git show."""
    result = subprocess.run(
        ["git", "show", "alto_uso:data/translations.json"],
        capture_output=True, text=True, cwd=ROOT, encoding="utf-8"
    )
    if result.returncode != 0:
        raise RuntimeError(f"git show failed: {result.stderr}")
    return json.loads(result.stdout)


def build_old_row_map(csv_path: Path) -> dict[str, tuple[str, str, str]]:
    """Build map: Row → (Tipo, Parola, Significato) from deprecated CSV."""
    row_map = {}
    with open(csv_path, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            key = row["Row"]
            row_map[key] = (row["Tipo"], row["Parola"], row["Significato"])
    return row_map


def build_new_id_map(csv_path: Path) -> dict[tuple[str, str, str], str]:
    """Build map: (Tipo, Parola, Significato) → New_ID from current CSV."""
    id_map = {}
    with open(csv_path, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            key = (row["Tipo"], row["Parola"], row["Significato"])
            id_map[key] = row["New_ID"]
    return id_map


def load_homograph_decisions(path: Path) -> dict[str, dict]:
    """Load homograph split decisions, filtering out non-dict entries."""
    with open(path, encoding="utf-8") as f:
        raw = json.load(f)
    return {k: v for k, v in raw.items() if isinstance(v, dict)}


def main() -> None:
    # Load all data
    old_trans = load_old_translations()
    old_row_map = build_old_row_map(OLD_CSV)
    new_id_map = build_new_id_map(NEW_CSV)
    decisions = load_homograph_decisions(DECISIONS_PATH)

    with open(TRANS_PATH, encoding="utf-8") as f:
        translations: dict[str, dict] = json.load(f)

    # Track split old Row IDs for special handling
    split_row_ids = set(decisions.keys())

    migrated = 0
    skipped_fondamentale = 0
    skipped_already_exists = 0
    skipped_split = 0
    unmapped = 0

    for old_row, english in old_trans.items():
        # Look up old Row → (Tipo, Parola, Significato)
        if old_row not in old_row_map:
            print(f"  UNMAPPED: Row {old_row} not found in deprecated CSV")
            unmapped += 1
            continue

        tipo, parola, sig = old_row_map[old_row]

        # Skip Fondamentale entries — already complete
        if tipo == "Fondamentale":
            skipped_fondamentale += 1
            continue

        # Handle split entries
        if old_row in split_row_ids:
            decision = decisions[old_row]
            if decision.get("action") == "split":
                # The split created multiple new rows — use translations from decisions file
                for split in decision["splits"]:
                    # Find the new row matching this split's POS
                    # Build a lookup key: same (Tipo, Parola) but with the split's POS
                    # We need to find the New_ID for this specific split entry
                    # The splits were applied to Fondamentale entries, so the new rows
                    # keep the same Tipo. Try all Significato values.
                    found = False
                    for sig_val in ["", "1", "2", "3", "4", "5"]:
                        candidate_key = (tipo, parola, sig_val)
                        if candidate_key in new_id_map:
                            new_id = new_id_map[candidate_key]
                            if new_id not in translations:
                                translations[new_id] = {
                                    "english": split["english"],
                                    "example_it": "",
                                    "example_en": ""
                                }
                                found = True
                                migrated += 1
                                break
                    if not found:
                        pass  # Split target already has translation
                skipped_split += 1
                continue
            elif decision.get("action") == "narrow":
                # Narrowed entries keep their (Tipo, Parola, Sig) — just map normally
                pass

        # Normal mapping: (Tipo, Parola, Significato) → New_ID
        lookup_key = (tipo, parola, sig)
        if lookup_key not in new_id_map:
            print(f"  UNMAPPED: Row {old_row} ({tipo}, {parola}, {sig}) not in new CSV")
            unmapped += 1
            continue

        new_id = new_id_map[lookup_key]

        # Skip if already has a translation
        if new_id in translations:
            skipped_already_exists += 1
            continue

        # Add structured translation
        translations[new_id] = {
            "english": english,
            "example_it": "",
            "example_en": ""
        }
        migrated += 1

    # Write updated translations
    with open(TRANS_PATH, "w", encoding="utf-8") as f:
        json.dump(translations, f, indent=2, ensure_ascii=False)

    # Summary
    print(f"\n=== Migration Summary ===")
    print(f"Total entries on alto_uso branch: {len(old_trans)}")
    print(f"Migrated to new IDs:             {migrated}")
    print(f"Skipped (Fondamentale):          {skipped_fondamentale}")
    print(f"Skipped (already exists):        {skipped_already_exists}")
    print(f"Skipped (split entry):           {skipped_split}")
    print(f"Unmapped:                        {unmapped}")
    print(f"Total in translations_new_id.json: {len(translations)}")


if __name__ == "__main__":
    main()
