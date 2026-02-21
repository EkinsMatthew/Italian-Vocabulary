import pandas as pd
import json
from pathlib import Path

DEPRECATED = Path("./_deprecated")
DATA = Path("./data")

# Load the original data
words = pd.read_csv(DEPRECATED / "Nuovo Vocabolario di Base - Main.csv", dtype="string")

# Do some conversions and add a new ID column
words = (
    words.astype({"Row": "Int64", "Significato": "Int64"})
    .assign(
        Tipo=pd.Categorical(
            values=words["Tipo"],
            categories=["Fondamentale", "Alto Uso", "Alta Disponibilità"],
        )
    )
    .sort_values(["Tipo", "Parola", "Significato"])
    .reset_index(drop=True)
    .reset_index(names=["New_ID"])
    .assign(New_ID=lambda x: x.index + 1)
    .set_index("New_ID")
)

# Bring in the old translations
with open(Path(DEPRECATED / "translations.json"), "r") as f:
    translations = json.load(f)

# Get a dict of old id to new id
mapping = words["Row"].to_dict()

# Remap the new definitions
new_definitions = {}
for new_id, old_id in mapping.items():
    try:
        new_definitions[new_id] = translations[f"{old_id}"]
    except KeyError:
        continue

# Write out our transformed data
with open("data/translations_new_id.json", "w") as f:
    json.dump(new_definitions, f, indent=2)

words.drop(columns=["Row"]).to_csv(DATA / "nuovo_vocabolatio_di_base-New_ID.csv")
