#!/usr/bin/env python3
"""
Merge example sentences into translations_new_id.json.

Reads a batch file (JSON dict of id -> {example_it, example_en}) and
merges the examples into the main translations file.

Usage:
    uv run python src/merge_examples.py data/examples_batch_N.json
"""

import json
import sys
from pathlib import Path

TRANS_PATH = Path(__file__).parent.parent / "data" / "translations_new_id.json"


def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: uv run python src/merge_examples.py <batch_file.json>")
        sys.exit(1)

    batch_path = Path(sys.argv[1])
    with open(batch_path, encoding="utf-8") as f:
        batch: dict[str, dict] = json.load(f)

    with open(TRANS_PATH, encoding="utf-8") as f:
        translations: dict[str, dict] = json.load(f)

    merged = 0
    skipped = 0
    for key, examples in batch.items():
        if key in translations:
            translations[key]["example_it"] = examples["example_it"]
            translations[key]["example_en"] = examples["example_en"]
            merged += 1
        else:
            print(f"WARNING: ID {key} not found in translations")
            skipped += 1

    with open(TRANS_PATH, "w", encoding="utf-8") as f:
        json.dump(translations, f, indent=2, ensure_ascii=False)

    print(f"Merged {merged} examples ({skipped} skipped)")


if __name__ == "__main__":
    main()
