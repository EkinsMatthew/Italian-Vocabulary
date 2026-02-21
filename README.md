# 1. Italian Vocabulary Anki Deck Generator

Generates an `.apkg` Anki deck from the **Nuovo Vocabolario di Base** — a curated list of ~7,200 Italian words ranked by frequency and familiarity. English translations are stored in `data/translations.json` and the deck can be rebuilt incrementally as more translations are added.

## 1.1. Usage

```bash
uv run python src/generate_anki.py
```

Output: `italian_vocabulary.apkg` in the project root. Import into Anki desktop. Re-importing is safe — cards are keyed by stable Row-number GUIDs, so review history is preserved.

## 1.2. Translation Status

| Tier | Words | Status |
|------|-------|--------|
| Fondamentale | 2,001 | Complete |
| Alto Uso | 3,013 | Not started |
| Alta Disponibilità | 2,230 | Not started |

Translations live in `data/translations.json`, keyed by the CSV Row number (e.g. `{"2": "to, at, in (preposition)"}`). The script skips rows with no entry, so the deck can be built at any point with partial coverage.

## 1.3. Source Data

**File:** `data/Nuovo Vocabolario di Base - Main.csv` (7,243 words, UTF-8)

| Column | Description |
|--------|-------------|
| Row | Unique row number (used as stable card ID) |
| Tipo | Frequency tier: `Fondamentale`, `Alto Uso`, `Alta Disponibilità` |
| Parola | The Italian word |
| Significato | Homograph index (numeric — distinguishes same word, different meaning) |
| Parti del discorso | Part of speech in Italian abbreviations (e.g. `v.tr.`, `s.m.`, `agg.`) |
| Disambiguation | Clarifies homographs (e.g. "Letter" vs "Preposition" for *a*) |
| Root | Root/base word for derived forms |
| Group | Semantic group (e.g. `Demonym`, `Numbers`, `Colors`) |
| Special Note | Conjugation notes (e.g. `finire "isc" conjugation`) |
| Participio Passato Irregolare | Irregular past participle (e.g. `Irr PP: acceso`) |
| Aus. | Auxiliary verb for compound tenses (`Essere` when not avere) |
| Prep. Before Next Infinitive | Required preposition before a following infinitive (e.g. `a`, `di`) |
| Dizionario | Link to dictionary entry |

### 1.3.1. Tier Distribution

- **Fondamentale** — 2,001 words, covers ~90% of everyday Italian
- **Alto Uso** — 3,013 words, next most frequent
- **Alta Disponibilità** — 2,230 words, widely known to native speakers

## 1.4. Card Design

### 1.4.1. Note type: "Italian Vocabulary"

**Fields:** `Italian`, `English`, `PartOfSpeech`, `ExtraInfo`, `Tier`, `TierClass`, `DictionaryLink`

**Front:** word + part of speech

**Back:** word + part of speech + English translation + metadata badges + tier + dictionary link

### 1.4.2. ExtraInfo badges

Grammatical metadata is pre-rendered in Python as pill-shaped `<span class="badge">` elements and shown on the back of the card. The raw abbreviated values from the CSV are kept as-is:

| Source column | Example badge |
|---|---|
| Participio Passato Irregolare | `Irr PP: acceso` |
| Aus. | `Aus: Essere` |
| Special Note | `finire "isc" conjugation` |
| Prep. Before Next Infinitive | `+ a + inf.` |

A **reference card** (tagged `reference`) is included at the start of the deck with an HTML table explaining all abbreviations — parts of speech, badges, and tier meanings.

### 1.4.3. Tags

Each card is tagged for filtered study:

- `tier::fondamentale` / `tier::alto_uso` / `tier::alta_disponibilita`
- `pos::verb` / `pos::noun` / `pos::adjective` / `pos::adverb` / `pos::preposition`
- `group::colors`, `group::numbers`, `group::family`, etc. (when Group column is non-empty)

### 1.4.4. Homographs

Words with multiple entries (e.g. *piano* — noun, adjective, adverb, musical instrument) become separate cards, each with its own Row-number GUID and independent review history.

## 1.5. Dependencies

Managed via `uv` / `pyproject.toml`:

- `genanki >= 0.13.1`
- `pandas >= 3.0.1`
- `Python >= 3.14`
