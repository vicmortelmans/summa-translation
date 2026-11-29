#!/usr/bin/env python3
"""Optional Axters expressions and examples for terminology plan requests.

The Axters extract in ``axters-vanzon/axters_5_lemmata.json`` records, per
sense, a description, the Dutch renderings, fixed Latin expressions
(``uitdrukkingen``) and illustrative examples (``voorbeelden``).  This module
loads that file, resolves a review lemma to its Axters entry and turns the
senses relevant to a preferred rendering into request fields.

The module is optional: ``terminology_plan.py`` only reads/uses it when the
caller passes ``--axters``.  The Axters material is reference data for the
reviewer; it is never copied into the translation.
"""

from __future__ import annotations

import json
import logging
from pathlib import Path

from batch_glossary import normalize_key

logger = logging.getLogger(__name__)

DEFAULT_AXTERS_FILE = (
    Path(__file__).resolve().parent / "axters-vanzon" / "axters_5_lemmata.json"
)


def load_entries(path: Path) -> list[dict]:
    """Load and minimally validate the Axters extract."""
    try:
        with path.open("r", encoding="utf-8") as handle:
            payload = json.load(handle)
    except OSError as exc:
        raise ValueError(f"cannot read Axters file {path}: {exc}") from exc
    except json.JSONDecodeError as exc:
        raise ValueError(f"Axters file {path} is not valid JSON: {exc}") from exc

    entries = payload.get("entries") if isinstance(payload, dict) else payload
    if not isinstance(entries, list):
        raise ValueError(f"Axters file {path} has no 'entries' list")
    result: list[dict] = []
    for index, entry in enumerate(entries):
        if not isinstance(entry, dict):
            raise ValueError(f"Axters file {path}: entry {index} is not an object")
        lemma = str(entry.get("lemma", "")).strip()
        if not lemma:
            raise ValueError(f"Axters file {path}: entry {index} has no lemma")
        if not isinstance(entry.get("senses"), list):
            raise ValueError(f"Axters file {path}: entry {lemma!r} has no senses")
        result.append(entry)
    if not result:
        raise ValueError(f"Axters file {path} contains no entries")
    return result


def find_entry(
    entries: list[dict],
    lemma: str,
    known_forms: dict[str, str] | set[str],
) -> dict | None:
    """Resolve a review lemma to an Axters entry.

    An exact headword match wins.  Otherwise the entry lemma may equal one of
    the surface forms found in the run, which maps e.g. the reviewed candidate
    ``accido1`` to the Axters headword ``accidens``.
    """
    key = normalize_key(lemma)
    exact = [entry for entry in entries if normalize_key(entry["lemma"]) == key]
    if len(exact) == 1:
        return exact[0]
    if len(exact) > 1:
        logger.warning("Axters: multiple entries for %s; not using any", lemma)
        return None

    forms = {normalize_key(form) for form in known_forms}
    matches = [entry for entry in entries
               if normalize_key(entry["lemma"]) in forms]
    if len(matches) == 1:
        logger.info(
            "Axters: %s resolved to %s by surface form",
            lemma, matches[0]["lemma"],
        )
        return matches[0]
    if len(matches) > 1:
        logger.warning(
            "Axters: %s matches several entries (%s); not using any",
            lemma, ", ".join(entry["lemma"] for entry in matches),
        )
    return None


def _expression(expression: dict, sense_id: str) -> dict:
    renderings = expression.get("nl") or []
    if isinstance(renderings, str):
        renderings = [renderings]
    result = {
        "la": str(expression.get("la", "")).strip(),
        "nl": [str(item).strip() for item in renderings if str(item).strip()],
    }
    if expression.get("ingang"):
        result["headword"] = str(expression["ingang"])
    if expression.get("controle"):
        result["note"] = str(expression["controle"])
    result["sense"] = sense_id
    return result


def _example(example: dict, sense_id: str) -> dict:
    result = {
        "la": str(example.get("la", "")).strip(),
        "nl": str(example.get("nl", "")).strip(),
    }
    if example.get("bron_la"):
        result["source"] = str(example["bron_la"])
    if example.get("bron_nl"):
        result["translation_source"] = str(example["bron_nl"])
    if example.get("gebruikt_woord"):
        result["used"] = str(example["gebruikt_woord"])
    if example.get("controle"):
        result["note"] = str(example["controle"])
    result["sense"] = sense_id
    return result


def term_data(entry: dict, lemma: str) -> dict:
    """Return the request fields for one term.

    All senses of the resolved entry are included.  The model needs the other
    senses as well as the preferred one: they show where Axters uses a different
    rendering (e.g. ``per accidens`` for ``accidens``) and therefore help it
    decide when the preferred rendering would be wrong.
    """
    expressions: list[dict] = []
    examples: list[dict] = []
    for sense in entry.get("senses") or []:
        sense_id = str(sense.get("sense_id", "")).strip()
        expressions.extend(
            _expression(expression, sense_id)
            for expression in sense.get("uitdrukkingen") or []
        )
        examples.extend(
            _example(example, sense_id)
            for example in sense.get("voorbeelden") or []
        )

    data: dict = {}
    if expressions:
        data["expressions"] = expressions
    if examples:
        data["examples"] = examples
    if data and normalize_key(entry["lemma"]) != normalize_key(lemma):
        data["axters_lemma"] = entry["lemma"]
    return data

