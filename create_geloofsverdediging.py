#!/usr/bin/env python3
"""Build Aquinas summary paragraphs from translated JSON data.

The merged translation JSON only contains a sentence ``id`` and its
``translation``.  The reference (for example ``IIa-IIae, q. 67 pr.``) is
recovered from the run's ``10_input`` batch files, which map every sentence
``id`` to its ``reference``.
"""

from __future__ import annotations

import argparse
import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

BOOK_MAP = {
    "ia": 1,
    "ia-iiae": 2,
    "iia-iiae": 3,
    "iiia": 4,
    "suppl": 5,
}

VALID_LEMMAS = {"pr", "arg", "sc", "co", "ad"}

# Reference grammar (after normalisation):
#   <Book> [,] q. <n> [a. <n>] <lemma>[. <seq>]      or
#   <Book> [,] ap. <n> [a. <n>] <lemma>[. <seq>]
# where <lemma> is one of pr/arg/sc/co ("pr.", "arg. 3", ...) or "ad"
# ("ad 2", "ad arg.", "ad arg. 1").  A trailing sequential number identifies
# one objection/argument/sed contra within an article: sentences with the same
# number form one paragraph, and each number starts a new paragraph.  The
# number is not reproduced in the paragraph id, so several paragraphs may share
# one id.
REFERENCE_RE = re.compile(
    r"""
    ^\s*
    (?P<book>Ia-IIae|IIa-IIae|IIIa|Suppl|Ia)
    \s*,?\s+
    (?:q\.\s*(?P<quaestio>\d+)|ap\.\s*(?P<appendix>\d+))
    (?:\s+a\.\s*(?P<article>\d+))?
    (?:
        \s+(?P<lemma1>pr|arg|sc|co)\.(?:\s*(?P<sequence1>\d+))?
        |
        \s+(?P<lemma2>ad)(?:\s+(?P<general_reply>arg)\.)?(?:\s*(?P<sequence2>\d+))?
    )
    \s*$
    """,
    re.IGNORECASE | re.VERBOSE,
)


@dataclass(frozen=True)
class Reference:
    """A parsed Summa reference location."""

    book: int
    number: int
    appendix: bool
    article: int | None
    lemma: str
    sequence: int | None = None
    general_reply: bool = False

    @property
    def paragraph_id(self) -> str:
        segment = f"ap.{self.number}" if self.appendix else str(self.number)
        if self.article is None:
            return f"{self.book}.{segment}.{self.lemma}"
        return f"{self.book}.{segment}.{self.article}.{self.lemma}"

    @property
    def group_key(self) -> tuple[int, int, bool, int | None, str, bool, int | None]:
        """Identify one paragraph: the location plus the sequential number."""
        return (
            self.book,
            self.number,
            self.appendix,
            self.article,
            self.lemma,
            self.general_reply,
            self.sequence,
        )


def load_records(path: Path) -> list[dict[str, Any]]:
    """Load a JSON list or a dict containing a list."""
    raw = json.loads(path.read_text(encoding="utf-8"))

    if isinstance(raw, list):
        records = raw
    elif isinstance(raw, dict):
        for key in ("items", "records", "translations", "data", "results"):
            value = raw.get(key)
            if isinstance(value, list):
                records = value
                break
        else:
            raise ValueError(f"No list-like records found in JSON file: {path}")
    else:
        raise TypeError(f"Unsupported JSON root type in {path}: {type(raw).__name__}")

    return [item for item in records if isinstance(item, dict)]


def normalize_reference_text(reference: str) -> str:
    text = reference.strip()
    text = text.replace("s. c.", "sc.")
    text = text.replace("s.c.", "sc.")
    text = text.replace("S. C.", "sc.")
    text = re.sub(r"\s+", " ", text)
    return text


def parse_reference(reference: str) -> Reference | None:
    """Parse a reference such as ``IIa-IIae, q. 67 pr.`` into a Reference."""
    text = normalize_reference_text(reference)
    match = REFERENCE_RE.match(text)
    if not match:
        return None

    book = BOOK_MAP.get(match.group("book").lower())
    if book is None:
        return None

    lemma = (match.group("lemma1") or match.group("lemma2") or "").lower()
    if lemma not in VALID_LEMMAS:
        return None

    if match.group("quaestio") is not None:
        number = int(match.group("quaestio"))
        appendix = False
    else:
        number = int(match.group("appendix"))
        appendix = True

    article_text = match.group("article")
    article = int(article_text) if article_text is not None else None

    sequence_text = match.group("sequence1") or match.group("sequence2")
    sequence = int(sequence_text) if sequence_text is not None else None
    general_reply = match.group("general_reply") is not None

    return Reference(
        book=book,
        number=number,
        appendix=appendix,
        article=article,
        lemma=lemma,
        sequence=sequence,
        general_reply=general_reply,
    )


def build_paragraph_id(reference: str) -> str:
    """Return the paragraph id for a reference, e.g. ``3.67.pr``."""
    parsed = parse_reference(reference)
    if parsed is None:
        raise ValueError(f"Unable to parse reference: {reference!r}")
    return parsed.paragraph_id


def find_input_dir(json_path: Path) -> Path | None:
    """Locate the run's ``10_input`` directory by walking up from the JSON file."""
    for parent in json_path.parents:
        candidate = parent / "10_input"
        if candidate.is_dir():
            return candidate
    return None


def load_id_reference_map(input_dir: Path) -> dict[str, str]:
    """Build an ``id -> reference`` mapping from the run's input batch files."""
    mapping: dict[str, str] = {}
    for path in sorted(input_dir.glob("*.json")):
        raw = json.loads(path.read_text(encoding="utf-8"))

        if isinstance(raw, list):
            records = raw
        elif isinstance(raw, dict):
            records = next(
                (
                    raw[key]
                    for key in ("items", "records", "data", "results")
                    if isinstance(raw.get(key), list)
                ),
                [],
            )
        else:
            continue

        for record in records:
            if not isinstance(record, dict):
                continue
            sentence_id = record.get("id")
            reference = record.get("reference")
            if sentence_id is None or reference is None:
                continue
            mapping[str(sentence_id)] = str(reference).strip()

    return mapping


def collect_paragraphs(
    records: list[dict[str, Any]],
    id_to_reference: dict[str, str],
) -> tuple[list[tuple[str, str]], int, int]:
    """Group translations into paragraphs.

    Each paragraph is one sequential part of an article's lemma: for example
    ``arg. 1`` and ``arg. 2`` are separate paragraphs even though both carry the
    id ``<book>.<quaestio>.<article>.arg``.  Returns the paragraphs, the number
    of records without a usable reference and the number of records without a
    translation.
    """
    groups: dict[tuple[Any, ...], list[str]] = {}
    prefixes: dict[tuple[Any, ...], str] = {}
    order: list[tuple[Any, ...]] = []
    unresolved = 0
    empty = 0

    for record in records:
        sentence_id = str(record.get("id", "")).strip()
        reference = id_to_reference.get(sentence_id)
        if reference is None:
            # Fall back to a reference embedded in the record (legacy format).
            reference = str(record.get("reference", "")).strip()

        dutch = record.get("translation", record.get("dutch"))
        if not reference:
            unresolved += 1
            continue

        parsed = parse_reference(reference)
        if parsed is None:
            unresolved += 1
            continue

        if dutch is None:
            empty += 1
            continue

        key = parsed.group_key
        if key not in groups:
            order.append(key)
            groups[key] = []
            prefixes[key] = parsed.paragraph_id

        sentence = " ".join(str(dutch).split())
        if sentence:
            groups[key].append(sentence)

    paragraphs: list[tuple[str, str]] = []
    for key in order:
        paragraph = " ".join(groups[key])
        if paragraph:
            paragraphs.append((prefixes[key], paragraph))

    return paragraphs, unresolved, empty


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Create a Summa paragraph text file from JSON translation entries."
    )
    parser.add_argument(
        "json_path",
        type=Path,
        help="Path to the merged translations JSON (records with id + translation).",
    )
    parser.add_argument(
        "--input-dir",
        type=Path,
        help="Directory with the run's input batch files (default: the nearest "
        "'10_input' directory above the JSON file).",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("Aquino_Summa_00.txt"),
        help="Output text file (default: Aquino_Summa_00.txt).",
    )
    args = parser.parse_args()

    input_path = args.json_path.resolve()
    records = load_records(input_path)

    input_dir = args.input_dir.resolve() if args.input_dir else find_input_dir(input_path)
    if input_dir is None or not input_dir.is_dir():
        parser.error("Could not locate the run's 10_input directory; pass --input-dir.")

    id_to_reference = load_id_reference_map(input_dir)
    if not id_to_reference:
        parser.error(f"No id/reference pairs found in '{input_dir}'.")

    paragraphs, unresolved, empty = collect_paragraphs(records, id_to_reference)

    output_path = args.output
    with output_path.open("w", encoding="utf-8", newline="") as handle:
        for paragraph_id, paragraph in paragraphs:
            handle.write(f"{paragraph_id}\n")
            handle.write(f"{paragraph}\n")

    print(
        f"Read {len(records)} translations and {len(id_to_reference)} references "
        f"from {input_dir}"
    )
    if unresolved:
        print(f"Skipped {unresolved} records without a usable reference")
    if empty:
        print(f"Skipped {empty} records without a translation")
    print(f"Wrote {len(paragraphs)} paragraphs to {output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

