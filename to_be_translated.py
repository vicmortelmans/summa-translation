#!/usr/bin/env python3
"""Export untranslated Latin sentences from the XML corpus to a TSV file."""

from __future__ import annotations

import csv
from pathlib import Path
import re
import xml.etree.ElementTree as ET

import nltk
from nltk.tokenize import PunktSentenceTokenizer
from nltk.tokenize.punkt import PunktTrainer


BASE_DIR = Path(__file__).resolve().parent
XML_PATH = BASE_DIR / "xml_latin_nl.xml"
OUTPUT_PATH = BASE_DIR / "to_be_translated.tsv"
TRAINING_CORPUS_PATH = BASE_DIR / "align" / "latin_plain.txt"

# Abbreviations commonly found in Latin texts: biblical books, but also the
# patristic and scholastic works that are cited by an abbreviated title.
LATIN_ABBREVIATIONS = {
    "act",
    "angel",
    "apoc",
    "apocalyps",
    "bon",
    "caelest",
    "cathol",
    "civit",
    "coenob",
    "colos",
    "coniug",
    "constitut",
    "cor",
    "dan",
    "deut",
    "deuteron",
    "eccli",
    "eph",
    "esdr",
    "exod",
    "expos",
    "ezech",
    "gen",
    "gener",
    "generat",
    "heb",
    "iacob",
    "ierem",
    "instit",
    "ioan",
    "isai",
    "iudic",
    "iustit",
    "lib",
    "luc",
    "machab",
    "marc",
    "matth",
    "num",
    "perfect",
    "philip",
    "prov",
    "proverb",
    "reg",
    "regul",
    "rom",
    "sap",
    "thessal",
    "tob",
}

# Some works are cited with a two-part abbreviated title.  Punkt may still
# break such titles apart ("Generat." + "Animal.,"): the first part is known as
# an abbreviation, but the second part can look like a sentence starter.  The
# pairs below are joined again when a sentence starts with the second part.
TITLE_CONTINUATIONS = {
    ("angel", "hier"),
    ("bon", "coniug"),
    ("caelest", "hierarch"),
    ("canonic", "regul"),
    ("civit", "dei"),
    ("constitut", "princip"),
    ("expos", "cathol"),
    ("gener", "animal"),
    ("generat", "animal"),
    ("instit", "coenob"),
    ("perfect", "iustit"),
}

# Punkt learned the chapter numbers in the training corpus as frequent
# sentence starters, which makes it split after a preceding book abbreviation
# (e.g. "Exod. XV, ..." becomes "Exod." + "XV, ...").  A Roman numeral right
# after an abbreviation is a chapter or verse number, never a new sentence.
ROMAN_NUMERAL_RE = re.compile(r"^[ivxlcdm]+$", re.IGNORECASE)
ROMAN_NUMERAL_START_RE = re.compile(r"^[A-Z][A-Z]+")
ABBREVIATED_WORD_RE = re.compile(r"^([A-Za-z]+)[.,;:]")


def ensure_punkt() -> None:
    """Download NLTK sentence tokenizer data if it is not available."""
    try:
        nltk.data.find("tokenizers/punkt")
    except LookupError:
        nltk.download("punkt")


def load_training_tokenizer(corpus_path: Path) -> PunktSentenceTokenizer:
    """Train a custom Punkt tokenizer from a corpus file."""
    if not corpus_path.exists():
        raise FileNotFoundError(f"Training corpus not found: {corpus_path}")

    training_text = corpus_path.read_text(encoding="utf-8")
    trainer = PunktTrainer(training_text)
    params = trainer.get_params()

    # Add known abbreviations to prevent false sentence boundaries after a
    # book or work title (e.g. "Exod. XV", "Caelest. Hierarch.").
    params.abbrev_types.update(LATIN_ABBREVIATIONS)

    # Do not treat chapter numbers as frequent sentence starters; they occur
    # right after a book abbreviation and must stay in the same sentence.
    params.sent_starters = {
        starter
        for starter in params.sent_starters
        if not ROMAN_NUMERAL_RE.fullmatch(starter)
    }

    return PunktSentenceTokenizer(params)


def text_of(element: ET.Element | None) -> str:
    if element is None:
        return ""
    return " ".join("".join(element.itertext()).split())


def contains_abest(node: ET.Element | None) -> bool:
    if node is None:
        return False
    return any(child.tag == "abest" for child in node.iter())


def iter_untranslated_lemmas(root: ET.Element):
    for lemma in root.iter("lemma"):
        nl = lemma.find("nl")
        if contains_abest(nl):
            yield lemma


def continues_previous(sentence: str, previous: str) -> bool:
    """Return True when ``sentence`` is a fragment of ``previous``.

    Punkt occasionally still breaks a sentence after an abbreviation.  A
    fragment that starts with a lowercase word, with a chapter/verse number
    (Roman numeral) after a book abbreviation, or with the second part of a
    two-part abbreviated title (e.g. "Animal." after "Generat.") belongs to the
    previous sentence.
    """
    if not sentence:
        return False

    if sentence[0].isalpha() and sentence[0].islower():
        return True

    previous_tokens = previous.split()
    if not previous_tokens:
        return False

    # Only a capitalised abbreviation can be the first part of a citation
    # title; a lowercase token such as "cor." is an ordinary word at the end of
    # a sentence.
    last_token = previous_tokens[-1]
    if not (last_token[:1].isupper() and last_token.endswith(".")):
        return False

    previous_abbreviation = last_token[:-1].lower()
    if not previous_abbreviation:
        return False

    first_token = sentence.split()[0]
    abbreviated_word = ABBREVIATED_WORD_RE.match(first_token)
    is_roman_start = ROMAN_NUMERAL_START_RE.match(sentence) is not None
    if not abbreviated_word:
        return is_roman_start and previous_abbreviation in LATIN_ABBREVIATIONS

    current_abbreviation = abbreviated_word.group(1).lower()
    if (previous_abbreviation, current_abbreviation) in TITLE_CONTINUATIONS:
        return True

    return (
        is_roman_start
        and previous_abbreviation in LATIN_ABBREVIATIONS
    )


def main() -> None:
    ensure_punkt()
    tokenizer = load_training_tokenizer(TRAINING_CORPUS_PATH)

    tree = ET.parse(XML_PATH)
    root = tree.getroot()

    rows: list[dict[str, object]] = []
    icx = 0

    for lemma in iter_untranslated_lemmas(root):
        reference_element = lemma.find("reference")
        if reference_element is None:
            reference_element = lemma.find("refernce")
        if reference_element is None:
            reference_element = ET.Element("reference")

        latin = lemma.find("latin")
        if latin is None:
            continue

        latin_text = text_of(latin)
        if not latin_text:
            continue

        sentences = tokenizer.tokenize(latin_text)
        merged_sentences: list[str] = []

        for sentence in sentences:
            sentence = sentence.strip()
            if not sentence:
                continue

            if merged_sentences and continues_previous(sentence, merged_sentences[-1]):
                merged_sentences[-1] = f"{merged_sentences[-1]} {sentence}"
            else:
                merged_sentences.append(sentence)

        for sentence in merged_sentences:
            icx += 1
            rows.append(
                {
                    "latin": sentence,
                    "reference": text_of(reference_element),
                    "icx": icx,
                }
            )

    with OUTPUT_PATH.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=["latin", "reference", "icx"],
            delimiter="\t",
            lineterminator="\n",
        )
        writer.writeheader()
        writer.writerows(rows)

    print(f"Wrote {len(rows)} sentence rows to {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
