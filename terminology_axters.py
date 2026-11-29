#!/usr/bin/env python3
"""Optional Axters expressions and examples for terminology plan requests.

The Axters extract in ``axters-vanzon/axters_5_lemmata.json`` records, per
sense, a description, the Dutch renderings, fixed Latin expressions
(``uitdrukkingen``) and illustrative examples (``voorbeelden``).  This module
loads that file, resolves a review lemma to its Axters entry and turns the
entry into a compact request object.

The module is optional: ``terminology_plan.py`` only reads/uses it when the
caller passes ``--axters``.  The material is compacted into an ``axters``
object inside each term: sense descriptions and renderings, plus a small
default number of expressions/examples.  It is reference data for judging
exceptions, not a competing terminology policy; it is never copied into the
translation.
"""

from __future__ import annotations

import json
import logging
import re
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


_STOPWORDS = {
    "autem", "enim", "esse", "etiam", "quasi", "quod", "quae", "quia",
    "sicut", "sunt", "tamen", "unde", "velut", "quidem", "secundum",
    "propter", "aliqua", "aliquid", "omnis", "omnia", "ipsa", "ipsum",
}


def _content_sequence(text: str) -> list[str]:
    """Return lowercase content words in order."""
    return [
        word for word in re.findall(r"[a-zA-Z]+", text.lower())
        if len(word) >= 4 and word not in _STOPWORDS
    ]


def _content_tokens(text: str) -> set[str]:
    """Return lowercase content words for a crude Latin similarity score."""
    return set(_content_sequence(text))


def _similarity(source: str, text: str) -> int:
    """Approximate semantic overlap by shared content words."""
    return len(_content_tokens(source) & _content_tokens(text))


def _longest_run(source: str, text: str) -> int:
    """Return the longest contiguous run of shared content words."""
    left = _content_sequence(source)
    right = _content_sequence(text)
    best = 0
    for i in range(len(left)):
        for j in range(len(right)):
            length = 0
            while (i + length < len(left) and j + length < len(right)
                   and left[i + length] == right[j + length]):
                length += 1
            best = max(best, length)
    return best


def _select(
    items: list[dict],
    source: str,
    limit: int | None,
    threshold: int,
) -> list[dict]:
    """Select the most source-related items, preserving original tie order."""
    if limit is None:
        return items
    if limit <= 0:
        return []
    scored = [
        (index, _similarity(source, str(item.get("la", ""))), item)
        for index, item in enumerate(items)
    ]
    scored = [entry for entry in scored if entry[1] >= threshold]
    scored.sort(key=lambda entry: (-entry[1], entry[0]))
    return [item for _index, _score, item in scored[:limit]]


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


def _best_match(entry: dict, source: str) -> dict | None:
    """Return the most source-related expression/example, if close enough."""
    candidates: list[tuple[int, int, dict]] = []
    order = 0
    for sense in entry.get("senses") or []:
        sense_id = str(sense.get("sense_id", "")).strip()
        for expression in sense.get("uitdrukkingen") or []:
            la = str(expression.get("la", "")).strip()
            values = expression.get("nl") or []
            if isinstance(values, str):
                values = [values]
            rendering = str(values[0]).strip() if values else ""
            if la and rendering:
                candidates.append((
                    _similarity(source, la), order, {
                        "kind": "expression",
                        "la": la,
                        "nl": list(values),
                        "rendering": rendering,
                        "sense": sense_id,
                    },
                ))
            order += 1
        for example in sense.get("voorbeelden") or []:
            la = str(example.get("la", "")).strip()
            rendering = str(example.get("gebruikt_woord", "")).strip()
            if la and rendering:
                candidates.append((
                    _similarity(source, la), order, {
                        "kind": "example",
                        "la": la,
                        "nl": str(example.get("nl", "")).strip(),
                        "rendering": rendering,
                        "sense": sense_id,
                    },
                ))
            order += 1
    if not candidates:
        return None
    scored: list[tuple[int, float, int, int, dict]] = []
    for score, order, match in candidates:
        run = _longest_run(source, str(match.get("la", "")))
        length = len(_content_sequence(str(match.get("la", "")))) or 1
        coverage = run / length
        if run >= 4 and coverage >= 0.6:
            scored.append((run, coverage, score, order, match))
    if not scored:
        return None
    scored.sort(key=lambda item: (-item[0], -item[1], -item[2], item[3]))
    run, coverage, score, _order, match = scored[0]
    return {
        **match,
        "similarity": score,
        "longest_run": run,
        "coverage": round(coverage, 2),
    }


def term_data(
    entry: dict,
    source: str,
    *,
    max_expressions: int | None = 3,
    max_examples: int | None = 1,
) -> dict:
    """Return a compact ``axters`` evidence object for one term.

    Every sense gets its description and Axters renderings.  In compact mode,
    expressions and examples are filtered to those sharing content words with
    the target sentence, then capped per sense.  This keeps semantically
    relevant evidence available without repeating the entire entry.
    """
    senses: list[dict] = []
    for sense in entry.get("senses") or []:
        sense_id = str(sense.get("sense_id", "")).strip()
        renderings = sense.get("weergaven_axters") or []
        if isinstance(renderings, str):
            renderings = [renderings]
        expressions = _select(
            [
                _expression(expression, sense_id)
                for expression in sense.get("uitdrukkingen") or []
            ],
            source,
            max_expressions,
            threshold=2,
        )
        examples = _select(
            [
                _example(example, sense_id)
                for example in sense.get("voorbeelden") or []
            ],
            source,
            max_examples,
            threshold=2,
        )

        item: dict = {
            "sense": sense_id,
            "description": str(sense.get("omschrijving", "")).strip(),
            "renderings": [str(value).strip() for value in renderings
                           if str(value).strip()],
        }
        if expressions:
            item["expressions"] = expressions
        if examples:
            item["examples"] = examples
        senses.append(item)

    if not senses:
        return {}
    axters = {
        "lemma": entry["lemma"],
        "senses": senses,
    }
    match = _best_match(entry, source)
    if match:
        axters["match"] = match
    return {"axters": axters}

