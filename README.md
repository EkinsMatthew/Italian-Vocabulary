# 1. Italian Vocabulary Anki Deck Generator

Generates an `.apkg` Anki deck from the **Nuovo Vocabolario di Base** — a curated list of ~7,200 Italian words ranked by frequency and familiarity. Each card includes an English translation and an Italian/English example sentence pair for learning in context.

## 1.1. Usage

```bash
uv run python src/generate_anki.py
```

Output: `italian_vocabulary.apkg` in the project root. Import into Anki desktop. Re-importing is safe — cards are keyed by stable sequential IDs, so review history is preserved.

## 1.2. Translation Status

| Tier               | Words | Translations | Examples | Status      |
| ------------------ | ----- | ------------ | -------- | ----------- |
| Fondamentale       | 2,028 | 2,028        | 2,028    | Complete    |
| Alto Uso           | 3,013 | 3,013        | 3,013    | Complete    |
| Alta Disponibilità | 2,230 | 0            | 0        | Not started |
| **Total**          | **7,271** | **5,041** | **5,041** | **69%**  |

Translations and examples live in `data/translations_new_id.json`, keyed by sequential New_ID:

```json
{
  "42": {
    "english": "to love",
    "example_it": "Amo leggere libri di storia.",
    "example_en": "I love reading history books."
  }
}
```

The script skips rows with no entry, so the deck can be built at any point with partial coverage.

## 1.3. Source Data

**File:** `data/nuovo_vocabolatio_di_base-New_ID.csv` (7,271 words, UTF-8)

| Column                        | Description                                                            |
| ----------------------------- | ---------------------------------------------------------------------- |
| New_ID                        | Sequential ID (sorted by Tipo, Parola, Significato)                    |
| Tipo                          | Frequency tier: `Fondamentale`, `Alto Uso`, `Alta Disponibilità`       |
| Parola                        | The Italian word                                                       |
| Significato                   | Homograph index (numeric — distinguishes same word, different meaning) |
| Parti del discorso            | Part of speech in Italian abbreviations (e.g. `v.tr.`, `s.m.`, `agg.`) |
| Disambiguation                | Clarifies homographs (e.g. "Letter" vs "Preposition" for *a*)          |
| Root                          | Root/base word for derived forms                                       |
| Group                         | Semantic group (e.g. `Demonym`, `Numbers`, `Colors`)                   |
| Special Note                  | Conjugation notes (e.g. `finire "isc" conjugation`)                    |
| Participio Passato Irregolare | Irregular past participle (e.g. `Irr PP: acceso`)                      |
| Aus.                          | Auxiliary verb for compound tenses (`Essere` when not avere)           |
| Prep. Before Next Infinitive  | Required preposition before a following infinitive (e.g. `a`, `di`)    |
| Dizionario                    | Link to dictionary entry                                               |

### 1.3.1. Tier Distribution

- **Fondamentale** — 2,028 words, covers ~90% of everyday Italian
- **Alto Uso** — 3,013 words, next most frequent
- **Alta Disponibilità** — 2,230 words, widely known to native speakers

### 1.3.2. Homograph Splitting

27 words were split into distinct entries where the same spelling carries fundamentally different meanings (e.g. *fine* = "end" vs *fine* = "fine/thin", *capitale* = "capital city" vs *capitale* = "capital/funds"). Splitting decisions are recorded in `data/homograph_decisions.json`.

## 1.4. Card Design

### 1.4.1. Note type: "Italian Vocabulary"

**Fields:** `Italian`, `English`, `PartOfSpeech`, `ExtraInfo`, `Tier`, `TierClass`, `DictionaryLink`, `ExampleIT`, `ExampleEN`

**Front:** word + part of speech

**Back:** word + part of speech + English translation + example sentence + metadata badges + tier + [WordReference](https://www.wordreference.com) dictionary link

### 1.4.2. ExtraInfo badges

Grammatical metadata is pre-rendered in Python as pill-shaped `<span class="badge">` elements and shown on the back of the card. The raw abbreviated values from the CSV are kept as-is:

| Source column                 | Example badge              |
| ----------------------------- | -------------------------- |
| Participio Passato Irregolare | `Irr PP: acceso`           |
| Aus.                          | `Aus: Essere`              |
| Special Note                  | `finire "isc" conjugation` |
| Prep. Before Next Infinitive  | `+ a + inf.`               |

A **reference card** (tagged `reference`) is included at the start of the deck with an HTML table explaining all abbreviations — parts of speech, badges, and tier meanings.

### 1.4.3. Tags

Each card is tagged for filtered study:

- `tier::fondamentale` / `tier::alto_uso` / `tier::alta_disponibilita`
- `pos::verb` / `pos::noun` / `pos::adjective` / `pos::adverb` / `pos::preposition`
- `group::colors`, `group::numbers`, `group::family`, etc. (when Group column is non-empty)

### 1.4.4. Homographs

Words with multiple entries (e.g. *piano* — noun, adjective, adverb, musical instrument) become separate cards, each with its own sequential ID and independent review history.

## 1.5. Project Structure

```
vocabulary/
├── data/
│   ├── translations_new_id.json     # All translations + examples (5,041 entries)
│   ├── nuovo_vocabolatio_di_base-New_ID.csv  # Source word list (7,271 words)
│   ├── homograph_decisions.json     # Homograph split decisions (27 entries)
│   └── examples/                    # 51 batch files of example sentences
├── src/
│   ├── generate_anki.py             # Builds the .apkg deck
│   ├── merge_examples.py            # Merges example batches into translations
│   ├── split_homographs.py          # Handles homograph splitting
│   ├── migrate_alto_uso.py          # Migrated Alto Uso from old ID system
│   └── migrate_translations.py      # Migrated translations to new format
├── italian_vocabulary.apkg          # Generated Anki deck (5,041 cards)
└── _deprecated/                     # Old CSV and data files
```

## 1.6. Dependencies

Managed via `uv` / `pyproject.toml`:

- `genanki >= 0.13.1`
- `pandas >= 3.0.1`
- `Python >= 3.14`
