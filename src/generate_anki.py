#!/usr/bin/env python3
"""
Generate an Anki .apkg deck from the Nuovo Vocabolario di Base CSV.

Usage:
    uv run python src/generate_anki.py

Requires:
    data/nuovo_vocabolatio_di_base-New_ID.csv    (source word list)
    data/translations_new_id.json                (translations keyed by New_ID)

Output:
    italian_vocabulary.apkg
"""

import json
import os
import re

import genanki
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")

CSV_PATH = os.path.join(ROOT, "data", "nuovo_vocabolatio_di_base-New_ID.csv")
TRANS_PATH = os.path.join(ROOT, "data", "translations_new_id.json")
OUTPUT = os.path.join(ROOT, "italian_vocabulary.apkg")

# Stable IDs — do not change once the deck has been imported into Anki
MODEL_ID = 1607392319
REF_MODEL_ID = 1607392320
DECK_ID = 2059400110

# ---------------------------------------------------------------------------
# CSS
# ---------------------------------------------------------------------------

CARD_CSS = """
.card {
    font-family: Georgia, serif;
    text-align: center;
    background: #fafafa;
    color: #222;
    padding: 20px;
    max-width: 480px;
    margin: 0 auto;
}
.word {
    font-size: 2.2em;
    font-weight: bold;
    margin-bottom: 4px;
}
.pos {
    font-size: 0.85em;
    color: #888;
    font-style: italic;
    margin-bottom: 12px;
}
hr {
    border: none;
    border-top: 1px solid #ddd;
    margin: 14px 0;
}
.translation {
    font-size: 1.5em;
    margin-bottom: 14px;
    color: #1a1a2e;
}
.badges {
    display: flex;
    flex-wrap: wrap;
    justify-content: center;
    gap: 6px;
    margin-bottom: 14px;
}
.badge {
    display: inline-block;
    background: #e8e8e8;
    color: #444;
    border-radius: 12px;
    padding: 3px 10px;
    font-size: 0.78em;
    font-family: monospace;
}
.footer {
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 0.75em;
    color: #aaa;
    margin-top: 8px;
}
.tier-fondamentale { color: #b8860b; font-style: italic; }
.tier-alto-uso     { color: #4169e1; font-style: italic; }
.tier-alta-disp    { color: #888;    font-style: italic; }
.dict-link { color: #aaa; text-decoration: none; }
.dict-link:hover { text-decoration: underline; }
.footer-links {
    display: flex;
    gap: 12px;
}
.example {
    margin: 14px 0;
    padding: 10px;
    background: #f5f5f0;
    border-radius: 8px;
    font-size: 0.9em;
}
.example-it {
    font-style: italic;
    color: #333;
    margin-bottom: 4px;
}
.example-en {
    color: #666;
    font-size: 0.85em;
}
"""

# ---------------------------------------------------------------------------
# Note models
# ---------------------------------------------------------------------------

ITALIAN_MODEL = genanki.Model(
    MODEL_ID,
    "Italian Vocabulary",
    fields=[
        {"name": "Italian"},
        {"name": "English"},
        {"name": "PartOfSpeech"},
        {"name": "ExtraInfo"},  # pre-rendered HTML badge spans
        {"name": "Tier"},
        {"name": "TierClass"},  # CSS class name for tier colour
        {"name": "DictionaryLink"},
        {"name": "WordReferenceLink"},
        {"name": "Example"},
        {"name": "ExampleTranslation"},
    ],
    templates=[
        {
            "name": "Italian → English",
            "qfmt": """\
                <div class="card">
                    <div class="word">{{Italian}}</div>
                    <div class="pos">{{PartOfSpeech}}</div>
                </div>""",
            "afmt": """\
                <div class="card">
                    <div class="word">{{Italian}}</div>
                    <div class="pos">{{PartOfSpeech}}</div>
                    <hr>
                    <div class="translation">{{English}}</div>
                    {{#ExtraInfo}}<div class="badges">{{ExtraInfo}}</div>{{/ExtraInfo}}
                    {{#Example}}
                    <div class="example">
                        <div class="example-it">{{Example}}</div>
                        <div class="example-en">{{ExampleTranslation}}</div>
                    </div>
                    {{/Example}}
                    <div class="footer">
                        <span class="{{TierClass}}">{{Tier}}</span>
                        <div class="footer-links">
                            {{#DictionaryLink}}<a class="dict-link" href="{{DictionaryLink}}">Dictionary ↗</a>{{/DictionaryLink}}
                            {{#WordReferenceLink}}<a class="dict-link" href="{{WordReferenceLink}}">WordRef ↗</a>{{/WordReferenceLink}}
                        </div>
                    </div>
                </div>""",
        }
    ],
    css=CARD_CSS,
)

REF_MODEL = genanki.Model(
    REF_MODEL_ID,
    "Italian Vocab Reference",
    fields=[{"name": "Front"}, {"name": "Back"}],
    templates=[
        {
            "name": "Card 1",
            "qfmt": "<div style='font-family:Georgia;font-size:1.3em;font-weight:bold;text-align:center;padding:16px'>{{Front}}</div>",
            "afmt": "{{FrontSide}}<hr>{{Back}}",
        }
    ],
    css=CARD_CSS,
)

# ---------------------------------------------------------------------------
# Reference card content
# ---------------------------------------------------------------------------

REFERENCE_BACK = """
<div style="font-family:Georgia; font-size:0.9em; text-align:left; padding:10px">

<h3 style="margin-top:0">Parts of Speech (Parti del discorso)</h3>
<table style="border-collapse:collapse; width:100%">
  <tr><td style="padding:3px 10px"><b>s.m.</b></td><td>noun, masculine</td></tr>
  <tr><td style="padding:3px 10px"><b>s.f.</b></td><td>noun, feminine</td></tr>
  <tr><td style="padding:3px 10px"><b>s.m.inv. / s.f.inv.</b></td><td>invariable noun (plural same as singular)</td></tr>
  <tr><td style="padding:3px 10px"><b>v.tr.</b></td><td>transitive verb</td></tr>
  <tr><td style="padding:3px 10px"><b>v.intr.</b></td><td>intransitive verb</td></tr>
  <tr><td style="padding:3px 10px"><b>v.pronom.</b></td><td>pronominal verb (reflexive / reciprocal)</td></tr>
  <tr><td style="padding:3px 10px"><b>agg.</b></td><td>adjective (aggettivo)</td></tr>
  <tr><td style="padding:3px 10px"><b>avv.</b></td><td>adverb (avverbio)</td></tr>
  <tr><td style="padding:3px 10px"><b>prep.</b></td><td>preposition</td></tr>
  <tr><td style="padding:3px 10px"><b>cong.</b></td><td>conjunction (congiunzione)</td></tr>
  <tr><td style="padding:3px 10px"><b>pron.</b></td><td>pronoun</td></tr>
  <tr><td style="padding:3px 10px"><b>art.</b></td><td>article</td></tr>
  <tr><td style="padding:3px 10px"><b>inter.</b></td><td>interjection (interiezione)</td></tr>
  <tr><td style="padding:3px 10px"><b>num.</b></td><td>numeral</td></tr>
  <tr><td style="padding:3px 10px"><b>p.pass.</b></td><td>past participle (participio passato)</td></tr>
  <tr><td style="padding:3px 10px"><b>p.pres.</b></td><td>present participle (participio presente)</td></tr>
</table>

<h3>Extra Info badges</h3>
<table style="border-collapse:collapse; width:100%">
  <tr><td style="padding:3px 10px"><b>Irr PP: …</b></td><td>Irregular past participle (Participio Passato Irregolare)</td></tr>
  <tr><td style="padding:3px 10px"><b>Aus: Essere</b></td><td>Verb takes <i>essere</i> as auxiliary in compound tenses</td></tr>
  <tr><td style="padding:3px 10px"><b>finire "isc" conjugation</b></td><td>Verb inserts -isc- in present tense (io/tu/lui/loro forms)</td></tr>
  <tr><td style="padding:3px 10px"><b>+ a/di + inf.</b></td><td>Verb requires this preposition before a following infinitive</td></tr>
</table>

<h3>Frequency Tiers (Tipo)</h3>
<table style="border-collapse:collapse; width:100%">
  <tr><td style="padding:3px 10px; color:#b8860b"><b>Fondamentale</b></td><td>~2,000 words — covers ~90% of everyday Italian</td></tr>
  <tr><td style="padding:3px 10px; color:#4169e1"><b>Alto Uso</b></td><td>~3,000 words — next most frequent tier</td></tr>
  <tr><td style="padding:3px 10px; color:#888"><b>Alta Disponibilità</b></td><td>~2,200 words — widely known to native speakers</td></tr>
</table>

</div>
"""

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def make_extra_info_html(row: pd.Series) -> str:
    """Build ExtraInfo as a string of HTML badge <span> elements."""
    parts = []
    if row["Participio Passato Irregolare"]:
        parts.append(row["Participio Passato Irregolare"])
    if row["Aus."]:
        parts.append(f"Aus: {row['Aus.']}")
    if row["Special Note"]:
        parts.append(row["Special Note"])
    if row["Prep. Before Next Infinitive"]:
        parts.append(f"+ {row['Prep. Before Next Infinitive']} + inf.")
    return "".join(f'<span class="badge">{p}</span>' for p in parts)


def tier_class(tier: str) -> str:
    return {
        "Fondamentale": "tier-fondamentale",
        "Alto Uso": "tier-alto-uso",
        "Alta Disponibilità": "tier-alta-disp",
    }.get(tier, "")


def tier_tag(tier: str) -> str:
    return {
        "Fondamentale": "tier::fondamentale",
        "Alto Uso": "tier::alto_uso",
        "Alta Disponibilità": "tier::alta_disponibilita",
    }.get(tier, "")


def pos_tag(pos: str) -> str:
    if "v." in pos:
        return "pos::verb"
    if "s." in pos:
        return "pos::noun"
    if "agg." in pos:
        return "pos::adjective"
    if "avv." in pos:
        return "pos::adverb"
    if "prep." in pos:
        return "pos::preposition"
    return ""


def group_tag(group: str) -> str:
    if not group:
        return ""
    slug = re.sub(r"\s+", "_", group.strip().lower())
    return f"group::{slug}"


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


def main() -> None:
    df = pd.read_csv(CSV_PATH, encoding="utf-8", keep_default_na=False)

    if os.path.exists(TRANS_PATH):
        with open(TRANS_PATH, encoding="utf-8") as f:
            translations: dict[str, str | dict] = json.load(f)
    else:
        translations = {}

    deck = genanki.Deck(DECK_ID, "Italian Vocabulary :: Nuovo Vocabolario di Base")

    # Reference card (pinned at top via sort field ordering)
    deck.add_note(
        genanki.Note(
            model=REF_MODEL,
            fields=["Abbreviation Reference", REFERENCE_BACK],
            tags=["reference"],
        )
    )

    written = 0
    skipped = 0

    for _, row in df.iterrows():
        row_key = str(int(row["New_ID"]))
        entry = translations.get(row_key, "")

        # Support both flat string (legacy) and structured dict formats
        if isinstance(entry, dict):
            english = entry.get("english", "")
            example_it = entry.get("example_it", "")
            example_en = entry.get("example_en", "")
        else:
            english = entry
            example_it = ""
            example_en = ""

        if not english:
            skipped += 1
            continue

        tags = []
        for fn in (
            tier_tag(row["Tipo"]),
            pos_tag(row["Parti del discorso"]),
            group_tag(row["Group"]),
        ):
            if fn:
                tags.append(fn)

        word_for_url = row["Parola"].lower().strip()
        wordref_url = f"https://www.wordreference.com/iten/{word_for_url}"

        deck.add_note(
            genanki.Note(
                model=ITALIAN_MODEL,
                guid=genanki.guid_for(row_key),  # stable unique ID per row
                fields=[
                    row["Parola"],
                    english,
                    row["Parti del discorso"],
                    make_extra_info_html(row),
                    row["Tipo"],
                    tier_class(row["Tipo"]),
                    row["Dizionario"],
                    wordref_url,
                    example_it,
                    example_en,
                ],
                tags=tags,
            )
        )
        written += 1

    genanki.Package(deck).write_to_file(OUTPUT)

    print(f"Loaded {len(translations)} translations")
    print(f"Wrote   {written} cards -> {os.path.relpath(OUTPUT)}")
    print(f"Skipped {skipped} rows (no translation yet)")


if __name__ == "__main__":
    main()
