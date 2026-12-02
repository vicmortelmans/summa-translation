# Decisions

Decisions are current unless marked superseded.

## D1 — Pipeline stage order and directory numbering

**Decision:** the workflow runs `batch_input.py` → `batch_reference_sentences.py`
→ `batch_glossary.py` → `batch_translate.py` → `batch_merge.py`, followed by
`glossary_application_inventory.py` and
`analysis-glossary-consistency/scripts/analyse_glossary_consistency.py`.
Outputs are `10_input`, `20_references`, `25_glossary`, `30_translation`,
`40-merge`, plus `glossary-application-inventory.csv` and `glossary-consistency/`
at the run root (including `inter-batch-lemmata-disambiguation.csv`).

**Rationale:** `25_glossary` sits between references and translation so the
translation stage receives both `references` and `glossary` in its input, while
the numbering leaves room for future stages. The glossary stage consumes the
reference output rather than the raw input because references are produced
first and are preserved through the glossary stage. `batch_merge.py` combines
all translation batches and token counts into one job-level result, and the
final inventory/consistency stage reports how the glossary was applied and
where terminology drifted between batches.

**Alternatives:** inserting the glossary before references or merging it into
`batch_reference_sentences.py`; rejected to keep each script single-purpose and
independently callable. The analysis stage was initially run manually on
`run-glossary`; it is now part of the workflow so every run gets the report.

## D2 — Glossary entry shape

**Decision:** each glossary entry is
`{"source": <word as in the sentence>, "lemma": <CLTK lemma>, "definitions":
[<Dutch definition>, ...]}`. Entries are de-duplicated per sentence by the
resolved lexicon headword for exact matches, and by CLTK lemma for merged
groups, keeping the first occurring word form. `definitions` is the ordered
list of Axters senses of the matched entry, or the merged list when a CLTK
lemma is ambiguous; its first element is the preferred definition.

**Rationale:** the surface form is what the translator sees in the sentence,
the lemma identifies the term and enables consistency across inflections, and
the ordered list makes both the sense boundaries and the first-definition
preference explicit to the model. De-duplicating by resolved headword keeps
distinct headwords that share a CLTK lemma (e.g. `usura` and `usus`, both
`utor`) as separate entries.

**Superseded:** an earlier version used the lexicon headword as `source` and had
no `lemma` field; replaced on explicit user request. A later version stored a
comma-separated `translation` string; replaced by the `definitions` list. That
string remains the legacy shape accepted by the analysis scripts for existing
runs.

## D3 — Lexicon lookup and ambiguity resolution

**Decision:** load `axters-mistral/axters-scholastiek-lexicon-1937-cltk.json`
(path resolved relative to the script) and build two case-insensitive indexes:
`by_lemma` (headword → its single entry) and `by_cltk` (CLTK lemma → *all*
entries sharing it). Parenthetical parts of lemmas (`abstinere (se)`) are
removed before indexing/matching. Per token, resolution is:

1. **Exact headword match** — the word as it appears in the sentence equals a
   lexicon `lemma` → use that entry only.
2. **Exact lemmatized headword match** — the CLTK lemma equals a lexicon
   `lemma` → use that entry only.
3. **CLTK fallback** — the CLTK lemma matches a `cltk` key: one entry → use it;
   several entries → merge all their definitions, because none is primary.
4. **Surface-form CLTK fallback** — same single/merge treatment for the surface
   form; otherwise the word is omitted.

Within one sentence, an exact headword match suppresses the merged entry for
the same CLTK lemma, regardless of word order. Distinct exact headwords that
share a CLTK lemma remain separate entries.

**Merging:** split each definition on commas only (`/`, `;`, `:` stay inside a
sense), sort the lists stably by length (shortest first, ties in lexicon file
order), then take item *i* from each list round-robin, dropping duplicate
senses case-insensitively. The result is the ordered `definitions` list.
Example: `["a, b, c", "d, e"]` → `["d", "a", "e", "b", "c"]`; for `ago`
(`agere` 2, `actus` 3, `agens` 5) this yields
`["handelen", "daad", "werkend", "doen", "daadwerkelijkheid", "handelend",
"act", "doener", "dader", "werkende oorzaak"]`.

**Rationale:** the lexicon's `cltk` field is itself produced by
`LatinBackoffLemmatizer`, but an exact headword is stronger evidence than the
CLTK umbrella lemma. When only the umbrella lemma matches, there is no basis to
call one entry primary, so all senses are offered; the prompt then biases
towards the first (shortest list's first sense) and requires cross-sentence
consistency.

**Data facts:** 3,351 unique normalized lemmas (no duplicate headwords) and 168
CLTK keys shared by more than one lemma. Merging therefore mixes senses for
common verbs, e.g. `sum` (`esse`, `futurum`, `futurus`) →
`toekomstig, zijn, toekomst, aanzijn, het toekomstige`, and `dico` (`dicere`,
`dictum`) → `zegging, zeggen, verwoorden`.

**Known limitation:** lookups only match exact normalized forms; multi-word
lexicon keys and lemmatizer outputs absent from the lexicon are skipped (e.g.
`principia`, `interiora` in the sample sentence were not matched).

## D4 — Prompt treatment of the glossary

**Decision:** `prompts/translate.txt` instructs the model to use glossary
entries, to bias towards the first definition when several are listed, to
deviate only when the context clearly indicates a better one, and in that case
to align with the definition choice made in immediately preceding/following
sentences that use the same word (same lemma).

**Rationale:** the Axters lexicon lists definitions roughly in order of
importance; consistency of terminology across neighbouring sentences matters
more than per-sentence optimisation. Ensure the prompt is passed via
`--system-prompt` so the glossary field in the input is used.

## D5 — Command logging per stage

**Decision:** each stage appends its quoted command line (`shlex.quote` over
`sys.argv`) to a command file in its output directory; glossary and reference
stages append, `batch_input.py` (re)writes it.

**Rationale:** reproducible run logs per stage without a central log.

## D6 — Translation output is not merged with input

**Decision:** `batch_translate.py` writes only the model output
(`{"translations": [...]}`) and token usage; it does not merge translations back
into the input batch.

**Rationale:** keeps the model output auditable and separate from the input
batch; consumers can combine files explicitly when needed.

## D7 — Terminology harmonisation workflow

**Decision:** after a human reviews
`glossary-consistency/inter-batch-lemmata-disambiguation.csv`, a second,
independent workflow applies the decisions:
`terminology_workflow.sh <tag>` runs `terminology_plan.py` → `batch_translate.py`
(unchanged) → `terminology_apply.py`, lemma by lemma in review-file order, then
`batch_merge.py`, the stage-6 inventory/analysis on the corrected layer, and
`terminology_verify.py`. All artefacts live in `run-<tag>/50-terminology/`
(`10_plan`, `20_review`, `30_translation`, `40_changes`, `40-merge`,
`50_verification`); stages 1–5 of the preliminary run are never modified.

**Review CSV contract:** `lemma,translation,forms,note`. `forms` is a
semicolon-separated list of Latin surface forms; empty means the lemma-wide
default, and a form may belong to only one row per lemma. This lets a human give
different renderings for different senses of one lemma (e.g. noun `accidens` →
`bijkomstigheid`, verb `accidit` → `gebeuren`) without a per-form file.
`lemma_form_inventory.csv`, written by the new stage 7 of `batch_workflow.sh`,
lists every form with counts (the glossary stores only the first form per
sentence and lemma). `--review-csv` prefers the `.reviewed.csv` copy so a later
analysis run cannot overwrite human decisions. `exclude_ids` was dropped: form
rows plus the model's per-sentence exception mechanism cover the same cases more
readably.

**Per-item prompt content:** the Latin source, the current Dutch translation,
the target lemma entry (forms, preferred rendering, glossary definitions) and
`locked_terms` from
earlier lemma passes. Corpus `references` are deliberately not sent: for
`beatitudo` they use "geluk" in 285 of 413 sentences and would pull the model
back to the inconsistent term. Only sentences whose rendering differs from the
preferred term are reviewed (304 instead of 721 in `run-glossary`, 307 with the
`accido1` verb split); the goal is harmonisation, not retranslation.

**Selection and verification:** form matching is anchored on the lemma recorded
in the run's own glossary, not re-resolved against the current lexicon, because
the Axters/CLTK lexicon has changed since `run-glossary` was produced
(`accido` vs `accido1`). Preferred-term matching uses whole-word inflections
(`terminology_common.strict_variants`), not the inventory's derivational stems,
so "de gelukzalige" is not counted as "gelukzaligheid". Sentences already
containing the preferred term plus another glossary alternative are classified
`mixed` and reviewed; the plan warns about uncovered forms.

**Rationale:** the review is a narrow terminology edit, so one term per request,
minimal edits, explicit exception reporting (`applied=false` + reason), smaller
requests re-batched per lemma, and an auditable corrected layer are preferable
to re-running the translation or forcing every occurrence. Sequential
per-lemma application lets later passes see earlier corrections and lock them;
only three sentences in `run-glossary` contain two non-conforming candidates.

## D8 — Optional compact Axters evidence in terminology requests

**Decision:** `terminology_plan.py --axters [FILE]` optionally adds a compact
`axters` object to each request term.  `terminology_workflow.sh --axters`
enables it with `axters-vanzon/axters_5_lemmata.json`;
`--axters-file FILE` overrides the file.  The default is off, so existing plans
and revisions keep their shape.

An entry is resolved by exact headword first; otherwise its headword must equal
one of the run's surface forms (this maps `accido1` to `accidens`).  The
`axters` object contains the headword and all senses, but each sense is compact:

```json
"axters": {
  "lemma": "beatitudo",
  "senses": [{
    "sense": "beatitudo.1",
    "description": "...",
    "renderings": ["geluk", "zaligheid", "gelukzaligheid"],
    "expressions": [{"la": "...", "nl": ["..."], "sense": "beatitudo.1"}],
    "examples": [{"la": "...", "nl": "...", "sense": "beatitudo.1",
                  "source": "...", "used": "geluk"}]
  }],
  "match": {"kind": "example", "la": "...", "nl": "...", "rendering": "geluk",
            "sense": "beatitudo.1", "similarity": 4,
            "longest_run": 4, "coverage": 1.0}
}
```

Defaults are **3 expressions and 1 example per sense**; `--axters-max-expressions
N`, `--axters-max-examples N` and `--axters-full` control this.  In compact mode
expressions/examples are also filtered by shared content words with the target
sentence.  A `match` object is added only for a near-verbatim example
(longest content-word run >= 4 and coverage >= 0.6); the prompt requires using
its rendering as an `axters_match` exception.

The full Axters run (24 expressions + 9 examples for every beatitudo sentence)
inflated one request to ~82k input tokens and was followed by a 40-sentence
“geluk” block.  The compact, no-match control used ~25k tokens and left 2
non-conforming beatitudo sentences.  The final match-enabled run used ~17k
tokens and produced 27 `axters_match` exceptions (140 applied, 4 unverified):
Axters is now actually being used as evidence, but the result is more
variant-heavy than the strict default-only run.

**Default policy and evidence:** the preferred rendering is the default, but
Axters may justify a **specific** exception.  A matching expression/example that
is semantically close to the target occurrence can support another rendering
(`axters_match`), even though a mere list of alternatives or an unrelated
example cannot.  The prompt requires the model to cite the matching `la`
phrase/sense.  The output schema requires
`exception ∈ {none, part_of_speech, proper_name, fixed_expression,
different_sense, axters_match, other}`.  `terminology_apply.py` flags
`missing_exception`, `unknown_exception`, `missing_exception_reason`,
`weak_exception_reason` (generic “current translation uses …” reasons) and
`exception_on_applied`, and records `invalid_exceptions` in the
summary/report.

**Rationale:** Axters supplies useful sense and usage evidence, but its examples
come from a different translator (often De Cock, 1937 spelling) and
overwhelmingly use “geluk”.  Repeating the full entry for every sentence made
that evidence dominate the preferred term.  Compaction plus a default-policy
prompt (with a specific Axters-match exception) keeps the useful context while
making non-compliance visible.

## D9 — Quaestio-aligned batches

**Decision:** both batching points keep whole quaestiones together within their
maximum size:

- `batch_input.py --batch-size N` (default 500) packs whole consecutive
  quaestiones into input batches; a quaestio is split only when it alone exceeds
  `N`.
- `terminology_plan.py --sentences-per-request N` (default 50) packs selected
  sentences into request parts the same way.  The plan reads the `reference`
  field from `10_input` because `25_glossary` does not retain it, and adds a
  `quaestio` field to each request item.

The q key is the prefix through `q. <number>`: `Ia-IIae q. 3 a. 4 co.` →
`Ia-IIae q. 3`; `IIa-IIae, q. 154 a. 2` → `IIa-IIae, q. 154`.  Rows are never
reordered; only consecutive rows with the same key are grouped.  Missing
references fall back to `unknown`.  `quaestio_batching.py` contains the shared
key and packing logic.

**Rationale:** a quaestio is a natural discourse unit, and previous runs showed
terminology changing at batch/request boundaries inside a quaestio.  Packing
whole quaestiones reduces arbitrary mid-quaestio switches while preserving the
configured maximum prompt/batch size.  A quaestio larger than the maximum still
has to be split; the default 50-sentence terminology request splits `q. 3`
(91 selected sentences) and `q. 4` (60) only for that reason.  Existing run
artifacts are not rewritten.

