#!/usr/bin/env python3
"""Keep quaestiones together when splitting rows into batches.

The input TSV's ``reference`` column starts with a quaestio reference such as
``Ia-IIae q. 3 a. 4 co.``.  A batch may contain several complete quaestiones,
but a quaestio is split only when it is larger than the configured maximum.
"""

from __future__ import annotations

import re
from collections.abc import Callable, Sequence
from typing import TypeVar

T = TypeVar("T")

_QUAESTIO_RE = re.compile(r"^(.*?\bq\.\s*\d+)", re.IGNORECASE)


def quaestio_key(reference: str, fallback: str = "unknown") -> str:
    """Return the quaestio part of a Summa reference.

    ``Ia-IIae q. 3 a. 4 co.`` and ``IIa-IIae, q. 154 a. 2`` become
    ``Ia-IIae q. 3`` and ``IIa-IIae, q. 154``.  References without a question
    number fall back to the whole reference, then to ``fallback``.
    """
    text = (reference or "").strip()
    match = _QUAESTIO_RE.match(text)
    key = match.group(1).strip() if match else text
    return key or fallback


def group_consecutive_quaestiones(
    rows: Sequence[T],
    key_fn: Callable[[T], str],
) -> list[tuple[str, list[T]]]:
    """Group consecutive rows that belong to the same quaestio."""
    groups: list[tuple[str, list[T]]] = []
    for row in rows:
        key = key_fn(row)
        if groups and groups[-1][0] == key:
            groups[-1][1].append(row)
        else:
            groups.append((key, [row]))
    return groups


def pack_quaestio_batches(
    rows: Sequence[T],
    max_size: int,
    key_fn: Callable[[T], str],
) -> list[list[T]]:
    """Pack whole consecutive quaestiones into batches of at most ``max_size``.

    A quaestio is split only when its own size exceeds ``max_size``.  Rows are
    never reordered; a repeated quaestio key after another quaestio starts a
    new group.
    """
    if max_size < 1:
        raise ValueError("max_size must be at least 1")
    if not rows:
        return []

    groups = group_consecutive_quaestiones(rows, key_fn)
    batches: list[list[T]] = []
    current: list[T] = []

    for _key, group in groups:
        if len(group) > max_size:
            if current:
                batches.append(current)
                current = []
            for start in range(0, len(group), max_size):
                batches.append(group[start:start + max_size])
            continue

        if current and len(current) + len(group) > max_size:
            batches.append(current)
            current = []
        current.extend(group)

    if current:
        batches.append(current)
    return batches
