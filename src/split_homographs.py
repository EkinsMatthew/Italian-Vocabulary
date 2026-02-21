#!/usr/bin/env python3
"""
Apply homograph split decisions to the CSV and remap translations.

Reads data/homograph_decisions.json and applies splits/narrowings to
data/nuovo_vocabolatio_di_base-New_ID.csv, then remaps translations
in data/translations_new_id.json to match the new IDs.

Usage:
    uv run python src/split_homographs.py
"""

import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).parent.parent
CSV_PATH = ROOT / "data" / "nuovo_vocabolatio_di_base-New_ID.csv"
TRANS_PATH = ROOT / "data" / "translations_new_id.json"
DECISIONS_PATH = ROOT / "data" / "homograph_decisions.json"


def main() -> None:
    # Load data
    df = pd.read_csv(CSV_PATH, dtype="string")
    df["New_ID"] = df["New_ID"].astype("Int64")
    df["Significato"] = df["Significato"].astype("Int64")

    with open(TRANS_PATH, encoding="utf-8") as f:
        translations: dict[str, dict] = json.load(f)

    with open(DECISIONS_PATH, encoding="utf-8") as f:
        decisions: dict[str, dict] = json.load(f)

    # Remove the comment key
    decisions.pop("_comment", None)

    rows_to_drop = []
    rows_to_add = []
    splits_applied = 0
    narrows_applied = 0

    for old_id_str, decision in decisions.items():
        old_id = int(old_id_str)
        mask = df["New_ID"] == old_id
        if mask.sum() != 1:
            print(f"WARNING: Expected 1 row for New_ID={old_id}, found {mask.sum()}")
            continue

        original_row = df[mask].iloc[0]
        word = original_row["Parola"]
        tipo = original_row["Tipo"]

        if decision["action"] == "narrow":
            # Just change the POS and update translation
            df.loc[mask, "Parti del discorso"] = decision["new_pos"]
            # Update translation if provided
            if "english" in decision and old_id_str in translations:
                translations[old_id_str]["english"] = decision["english"]
            narrows_applied += 1
            print(f"  Narrowed: {word} ({decision['original_pos']} -> {decision['new_pos']})")

        elif decision["action"] == "split":
            # Find the next available Significato for this (Tipo, Parola) group
            same_word = df[(df["Parola"] == word) & (df["Tipo"] == tipo)]
            max_sig = same_word["Significato"].max()
            if pd.isna(max_sig):
                next_sig = 1
            else:
                next_sig = int(max_sig) + 1

            # Mark original row for removal
            rows_to_drop.append(df[mask].index[0])

            # Create new rows
            for i, split in enumerate(decision["splits"]):
                new_row = original_row.copy()
                new_row["Parti del discorso"] = split["pos"]
                # First split gets the original Significato if it had one,
                # otherwise starts at next_sig
                orig_sig = original_row["Significato"]
                if pd.notna(orig_sig) and i == 0:
                    new_row["Significato"] = orig_sig
                else:
                    new_row["Significato"] = next_sig
                    next_sig += 1
                # Temporarily set New_ID to 0; will be reassigned after sort
                new_row["New_ID"] = pd.NA
                rows_to_add.append(new_row)

            splits_applied += 1
            split_desc = " / ".join(
                f"{s['pos']} ({s['english'][:30]}...)" if len(s['english']) > 30
                else f"{s['pos']} ({s['english']})"
                for s in decision["splits"]
            )
            print(f"  Split: {word} -> {split_desc}")

    # Apply changes
    df = df.drop(rows_to_drop)
    if rows_to_add:
        new_df = pd.DataFrame(rows_to_add)
        df = pd.concat([df, new_df], ignore_index=True)

    # Re-sort and reassign IDs (same logic as convert_ids_to_sequential.py)
    df["Tipo"] = pd.Categorical(
        values=df["Tipo"],
        categories=["Fondamentale", "Alto Uso", "Alta Disponibilità"],
    )
    df = (
        df.sort_values(["Tipo", "Parola", "Significato"])
        .reset_index(drop=True)
    )
    df["New_ID"] = range(1, len(df) + 1)

    # Build old_id -> new_id mapping for translations
    # We need to map from original New_IDs to new New_IDs
    # For non-split rows, the original ID is preserved in the data
    # For split rows, we need to match by (Parola, Tipo, Significato, POS)

    # First, reload original CSV to get the old mapping
    old_df = pd.read_csv(CSV_PATH, dtype="string")
    old_df["New_ID"] = old_df["New_ID"].astype("Int64")

    # Build mapping: old_id -> new_id for non-split entries
    old_id_to_new_id: dict[int, int] = {}
    split_old_ids = {int(k) for k in decisions.keys() if decisions[k]["action"] == "split"}

    for _, old_row in old_df.iterrows():
        old_id = int(old_row["New_ID"])
        if old_id in split_old_ids:
            continue  # handled separately

        # Find this row in the new df by matching key columns
        word = old_row["Parola"]
        tipo = old_row["Tipo"]
        pos = old_row["Parti del discorso"]
        sig = old_row["Significato"]

        # For narrowed entries, POS has changed — match by word+tipo+sig
        narrowed_ids = {int(k) for k in decisions.keys() if decisions[k]["action"] == "narrow"}
        if old_id in narrowed_ids:
            new_pos = decisions[str(old_id)]["new_pos"]
            matches = df[
                (df["Parola"] == word) &
                (df["Tipo"] == tipo) &
                (df["Parti del discorso"] == new_pos)
            ]
            if pd.notna(sig):
                matches = matches[matches["Significato"].astype(str) == str(sig)]
        else:
            matches = df[
                (df["Parola"] == word) &
                (df["Tipo"] == tipo) &
                (df["Parti del discorso"] == pos)
            ]
            if pd.notna(sig):
                matches = matches[matches["Significato"].astype(str) == str(sig)]

        if len(matches) == 1:
            old_id_to_new_id[old_id] = int(matches.iloc[0]["New_ID"])
        elif len(matches) > 1:
            # Multiple matches — try exact sig match
            old_id_to_new_id[old_id] = int(matches.iloc[0]["New_ID"])
        else:
            print(f"WARNING: Could not map old ID {old_id} ({word}) to new ID")

    # Remap translations
    new_translations: dict[str, dict] = {}

    for old_id_str, entry in translations.items():
        old_id = int(old_id_str)

        if old_id in split_old_ids:
            # This entry was split — create new entries from decisions
            decision = decisions[old_id_str]
            word = decision["word"]
            for split in decision["splits"]:
                # Find the new row matching this split
                matches = df[
                    (df["Parola"] == word) &
                    (df["Parti del discorso"] == split["pos"])
                ]
                if len(matches) >= 1:
                    new_id = int(matches.iloc[0]["New_ID"])
                    new_translations[str(new_id)] = {
                        "english": split["english"],
                        "example_it": "",
                        "example_en": "",
                    }
                else:
                    print(f"WARNING: Could not find new row for {word} ({split['pos']})")
        elif old_id in old_id_to_new_id:
            new_id = old_id_to_new_id[old_id]
            new_translations[str(new_id)] = entry
        else:
            print(f"WARNING: Translation for old ID {old_id} has no mapping")

    # Write outputs
    df = df.set_index("New_ID")
    df.to_csv(CSV_PATH)

    with open(TRANS_PATH, "w", encoding="utf-8") as f:
        json.dump(new_translations, f, indent=2, ensure_ascii=False)

    print(f"\nDone!")
    print(f"  Splits applied: {splits_applied} (created {len(rows_to_add)} new rows)")
    print(f"  Narrows applied: {narrows_applied}")
    print(f"  Total CSV rows: {len(df)}")
    print(f"  Total translations: {len(new_translations)}")


if __name__ == "__main__":
    main()
