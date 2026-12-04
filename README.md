# Summa Theologiae — Latin to Dutch machine translation

A batch pipeline that translates Thomas Aquinas' *Summa Theologiae* from Latin
into Dutch. Each Latin sentence is translated by an LLM (OpenAI Responses API)
with two kinds of supporting context:

- **references** — semantically similar Latin sentences with existing Dutch
  translations, retrieved from a vector index;
- **glossary** — Dutch definitions of the sentence's Latin words, taken from the
  Axters *Scholastiek Lexicon* (1937).

After the translation run, a consistency analysis finds terminology that drifted
between batches. A human fills in the preferred renderings, and a second,
independent workflow harmonises the translations without retranslating the
whole corpus.

The repository contains the complete code plus the archived final run,
[`run-complete.zip`](run-complete.zip).

## Final result

The 2026-12-02 run translated the complete untranslated corpus:

| Item | Value |
| --- | ---: |
| Sentences translated | 63,671 |
| Input batches | 166 |
| Glossary applications | 373,617 |
| Distinct lemmas in the glossary | 2,074 |
| Consistency candidates flagged | 50 |
| Lemmas harmonised in the terminology pass | 12 |
| Merged token usage (main run) | 30,767,545 input / 2,466,103 output |
| Merged token usage (incl. terminology review) | 31,020,055 input / 2,546,509 output |

The terminology pass applied 1,031 revisions. Across the 12 harmonised lemmas,
non-conforming glossary applications dropped from 1,040 to 110; 113 rows were
flagged for human inspection (97 of them for `ira`).

## Repository layout

| Path | Purpose |
| --- | --- |
| `batch_workflow.sh` | End-to-end translation pipeline (stages 1–7). |
| `batch_input.py` | Splits the TSV into input batches, keeping whole quaestiones. |
| `batch_reference_sentences.py` | Retrieves similar sentences via `vector.search`. |
| `batch_glossary.py` | Builds the per-sentence Axters glossary (CLTK lemmatisation). |
| `batch_translate.py` | Calls the OpenAI Responses API with a JSON output schema. |
| `batch_merge.py` | Merges translation batches and token counts. |
| `quaestio_batching.py` | Shared quaestio key/packing logic for both workflows. |
| `to_be_translated.py` | Exports untranslated Latin sentences from the XML corpus to TSV. |
| `to_be_translated.tsv` | The input corpus: `latin`, `reference`, `icx` (63,671 rows). |
| `xml_latin_nl.xml` | Latin/Dutch TEI source corpus. |
| `glossary_application_inventory.py` | Per-sentence inventory of glossary use. |
| `analysis-glossary-consistency/` | Cross-batch terminology analysis and its README. |
| `terminology_workflow.sh` | Applies human-reviewed terminology decisions. |
| `terminology_plan.py` | Plans which sentences need harmonisation; builds API requests. |
| `terminology_apply.py` | Applies model revisions into a corrected translation layer. |
| `terminology_verify.py` | Before/after verification of the corrected layer. |
| `terminology_common.py`, `terminology_forms.py` | Shared matching, loading and form logic. |
| `terminology_form_inventory.py` | Lists every Latin form of each candidate lemma. |
| `terminology_axters.py` | Resolves and compacts Axters lexicon evidence. |
| `create_geloofsverdediging.py` | Builds paragraph text from a merged translations file. |
| `add_axters_entries.py` | Idempotently adds entries to the Axters extract. |
| `prompts/translate.txt` | System prompt for translation. |
| `prompts/terminology-review.txt` | System prompt for terminology review. |
| `prompts/archived/` | Superseded prompt versions. |
| `schemas/translate.schema.json` | Structured-output schema for translation. |
| `schemas/terminology_review.schema.json` | Structured-output schema for terminology review. |
| `vector/` | Embedding database builder and similarity search. |
| `bm25/` | Alternative BM25 lexical retrieval (not used by the workflow). |
| `align/` | hunalign-based Latin/Dutch alignment of the TEI corpus. |
| `axters-mistral/` | Axters lexicon JSON files and OCR/lemmatisation scripts. |
| `axters-vanzon/axters_5_lemmata.json` | Cleaned Axters entries (17 lemmas) used as review evidence. |
| `index-thomisticus/`, `create_db.py`, `model.sql`, `load_latin.py`, `load_dutch.py` | Older database/index tooling. |
| `extract_terms.py`, `ai.py`, `translate_list.py`, `test_translate_list.py`, `translation_compare.py` | Earlier experiments and comparison tools. |
| `requirements.txt` | Python dependencies. |
| `.cline/memory/` | Durable project knowledge: architecture, decisions, solutions, current state. |
| `run-complete.zip` | Archived final run (see below). |

## The archived final run: `run-complete.zip`

The directory `run-complete/` is **not** tracked — `.gitignore` excludes
`run*/`. The complete result is committed as the archive
`run-complete.zip` (76 MB, about 388 MB uncompressed, 1,480 entries).
Unpacking it with `unzip run-complete.zip` recreates `run-complete/`.

> The paths in this section are paths **inside the archive**, not files in the
> git working tree.

```text
run-complete/
├── 10_input/                      # 166 batch files + batch_input_command.txt
├── 20_references/                 # 166 batch files + command log
├── 25_glossary/                   # 166 batch files + command log (Axters glossary)
├── 30_translation/                # 166 model-output batches, tokens/ (166 files),
│                                  #   system_prompt.txt, error/resume/command logs
├── 40-merge/
│   ├── translations.json          # merged base layer: 63,671 translations
│   ├── tokens.json                # summed token usage
│   └── batch_merge_command.txt
├── glossary-application-inventory.csv
├── glossary-consistency/          # stage-6 analysis (10 files)
│   ├── report.md / report.html
│   ├── candidate_lemmas.csv
│   ├── inter-batch-lemmata-disambiguation.csv
│   ├── inter-batch-lemmata-disambiguation.reviewed.csv   # human decisions
│   ├── lemma_form_inventory.csv
│   ├── lemma_batch_counts.csv
│   ├── lemma_occurrences.csv
│   ├── summary.json
│   └── terminology_form_inventory_command.txt
└── 50-terminology/                # terminology harmonisation layer
    ├── 10_plan/                   # reviewed.csv, summary.json, command log,
    │                              #   plan/<lemma>.csv, requests/<lemma>/partNN.json
    ├── 20_review/                 # model output per lemma (12 lemma directories)
    ├── 30_translation/            # corrected layer: 166 batches + tokens/
    ├── 40_changes/                # changes.csv, exceptions.csv, per-lemma CSVs,
    │   └── summary/               #   report.md and per-lemma counters
    ├── 40-merge/                  # FINAL translations.json + tokens.json
    └── 50_verification/           # comparison.csv, report.md,
                                   #   glossary-application-inventory.csv,
                                   #   glossary-consistency/ (7 files)
```

**Which file is the final translation?**
`run-complete/50-terminology/40-merge/translations.json` — the merged,
terminology-harmonised layer with all 63,671 sentences. The pre-harmonisation
result is `run-complete/40-merge/translations.json`; both contain the same
number of sentences, so they can be compared directly.

The archive also contains the intermediate artefacts needed to audit or resume
the run: per-sentence references and glossaries, all model outputs and token
counts, the consistency report, the reviewed CSV, the per-lemma change and
exception reports, and the before/after verification.

## Translation pipeline

`batch_workflow.sh <tsv-file> <start-id> <end-id> <tag> [options]` runs seven
stages. Stages 1–5 write to numbered directories under `run-<tag>/`; stages 6–7
write the analysis outputs at the run root.

| Stage | Script | Input | Output |
| --- | --- | --- | --- |
| 1 | `batch_input.py` | TSV + id range | `10_input/*.json` |
| 2 | `batch_reference_sentences.py` | `10_input/*.json` | `20_references/*.json` |
| 3 | `batch_glossary.py` | `20_references/*.json` | `25_glossary/*.json` |
| 4 | `batch_translate.py` | `25_glossary/*.json` | `30_translation/*.json` + `tokens/` |
| 5 | `batch_merge.py` | `30_translation/*.json` | `40-merge/translations.json`, `tokens.json` |
| 6 | `glossary_application_inventory.py`, `analysis-glossary-consistency/scripts/analyse_glossary_consistency.py` | `25_glossary/` + `30_translation/` | `glossary-application-inventory.csv`, `glossary-consistency/` |
| 7 | `terminology_form_inventory.py` | `glossary-consistency/` + `25_glossary/` | `glossary-consistency/lemma_form_inventory.csv` |

Key behaviours:

- **Quaestio-aligned batches.** `batch_input.py --batch-size` (default 500)
  packs whole consecutive quaestiones; a quaestio is split only when it alone
  exceeds the maximum. `quaestio_batching.py` holds the shared logic.
- **References.** `vector.search.find_similar()` uses the `BAAI/bge-m3`
  embedding model and a local Qdrant store (`vector/vector_db`, collection
  `latin_sentences`, built by `vector/build_database.py`).
- **Glossary.** `batch_glossary.py` lemmatises each word with the CLTK
  `LatinBackoffLemmatizer` and resolves it against
  `axters-mistral/axters-scholastiek-lexicon-1937-cltk.json` (3,351 lemmas).
  Exact headword matches win; otherwise all entries sharing the CLTK lemma are
  merged, shortest definition list first, round-robin.
- **Translation.** `batch_translate.py` sends JSON `items` with
  `schemas/translate.schema.json` and `prompts/translate.txt`, retries once on
  `ValueError`, requires the returned ids to match the input ids exactly and in
  order, and writes only the model output plus token usage.
- **Merge.** `batch_merge.py` rejects duplicate translation ids and sums every
  token category.

## Terminology harmonisation

`batch_workflow.sh` ends with `glossary-consistency/` and, in particular,
`inter-batch-lemmata-disambiguation.csv` (`lemma,translation,forms,note`). A
human fills in the preferred rendering per lemma (optionally per Latin surface
form), saves the file as `inter-batch-lemmata-disambiguation.reviewed.csv`, and
runs:

```bash
./terminology_workflow.sh <tag> [--axters]
```

The workflow writes only under `run-<tag>/50-terminology/` and never modifies
stages 1–5:

| Stage | Script | Output |
| --- | --- | --- |
| plan | `terminology_plan.py` | `10_plan/` (`reviewed.csv`, `plan/`, `requests/`, `summary.json`) |
| review | `batch_translate.py` + `schemas/terminology_review.schema.json` + `prompts/terminology-review.txt` | `20_review/<lemma>/partNN.json` |
| apply | `terminology_apply.py` | `30_translation/batch<N>.json`, `40_changes/` |
| merge | `batch_merge.py` | `40-merge/translations.json` |
| verify | inventory + consistency analysis + `terminology_verify.py` | `50_verification/` |

Only sentences that do not already use the preferred rendering are reviewed.
Lemmas are processed sequentially in review-file order, so later passes see —
and lock — earlier corrections. Declined terms are recorded with an `exception`
category (`part_of_speech`, `proper_name`, `fixed_expression`,
`different_sense`, `axters_match`, `other`); `terminology_apply.py` flags
missing, unknown, generic or inconsistent exception reasons for human review.

With `--axters`, `terminology_plan.py` adds compact Axters evidence to each
request term: all senses and renderings, plus a limited number of expressions
and examples (default 3 and 1 per sense; `--axters-full` includes everything).
The 17 cleaned entries live in `axters-vanzon/axters_5_lemmata.json`. The
preferred rendering remains the default; a specific, semantically close Axters
expression or example can justify an `axters_match` exception.

## Data formats

Sentence row inside a batch:

```json
{
  "id": "10626",
  "source": "Latin sentence",
  "references": [{"source": "...", "translation": "..."}],
  "glossary": [
    {"source": "beatitudinem", "lemma": "beatitudo", "definitions": ["geluk", "zaligheid", "gelukzaligheid"]}
  ]
}
```

Glossary files written before the `definitions` change store a comma-separated
`translation` string; the analysis scripts accept both shapes.

Translation output (`schemas/translate.schema.json`):

```json
{"translations": [{"id": "...", "translation": "..."}]}
```

## Getting started

1. **Python environment.** The project was developed with Python 3.12. The
   scripts are normally run with `./env/bin/python`; create that environment and
   install `requirements.txt`. `cltk` is **not** listed in `requirements.txt`;
   install CLTK 1.5.0 manually and fetch the Latin models with
   `install_lat_models_cltk.py`, otherwise `batch_glossary.py` fails.
2. **Credentials.** Set `OPENAI_API_KEY` for the translation stages and
   `HF_TOKEN` for the embedding model. `.gitignore` excludes the environment,
   run directories and local key files.
3. **Rebuild the input (optional).** `./env/bin/python to_be_translated.py`
   regenerates `to_be_translated.tsv` from `xml_latin_nl.xml`; the committed TSV
   already contains all 63,671 sentences.
4. **Run the pipeline.**

   ```bash
   ./batch_workflow.sh to_be_translated.tsv 1 63671 complete --batch-size 500
   ```

5. **Review the terminology and harmonise.** Unpack `run-complete.zip` (or use
   your own run directory), fill in
   `run-complete/glossary-consistency/inter-batch-lemmata-disambiguation.csv`,
   save it as `...reviewed.csv`, and run:

   ```bash
   ./terminology_workflow.sh complete --axters
   ```

   Validate a review file without spending API calls with `--dry-run`.

The consistency analysis can also be run on its own; see
[`analysis-glossary-consistency/README.md`](analysis-glossary-consistency/README.md)
for the thresholds, report contents and review workflow.

## Resources and auxiliary tooling

- `align/` contains the hunalign alignment of the Latin/Dutch TEI corpus
  (`latin_nl_align.txt`, `nld-lat.tei`, helper and merge scripts). The vector
  and BM25 indexes are built from that aligned text.
- `vector/` builds and queries the embedding index; `bm25/` contains an
  alternative lexical retriever that is not part of the workflow.
- `axters-mistral/` contains the OCR/extraction pipeline for the Axters lexicon
  (`mistral-ocr.py`, `ocr-axters-mistral.py`, `lemmatize_axters.py`) and the
  generated lexicon JSON files.
- `create_geloofsverdediging.py` turns a merged `translations.json` into
  paragraph text, recovering each sentence's reference from the run's
  `10_input` files and grouping by article and lemma.
- `index-thomisticus/`, `create_db.py`, `model.sql`, `load_latin.py`,
  `load_dutch.py`, `extract_terms.py`, `ai.py`, `translate_list.py`,
  `test_translate_list.py` and `translation_compare.py` are older or auxiliary
  database, extraction and comparison tools; they are not used by
  `batch_workflow.sh`.

## Conventions and caveats

- Scripts are standalone `argparse` CLIs with `logging` and a module-level
  `logger`. JSON is written with `ensure_ascii=False, indent=2`.
- Each batch keeps its input filename across stages; stage scripts append their
  command line to a log file in the output directory.
- No automated test suite exists; validation is manual (compile checks, sample
  batches, JSON assertions).
- Glossary lookups only match exact normalised forms. Multi-word lexicon keys
  and lemmatiser outputs absent from the lexicon are skipped, and ambiguous CLTK
  lemmas can merge senses from different parts of speech.
- `cltk` is missing from `requirements.txt`, so rebuilding the environment from
  that file alone breaks the glossary stage.
- Run directories, local databases and generated text outputs are not tracked;
  use `run-complete.zip` for the archived result.

## Project memory

Durable design knowledge is kept in `.cline/memory/`:

- [`architecture.md`](.cline/memory/architecture.md) — components, data flow,
  stages, conventions.
- [`decisions.md`](.cline/memory/decisions.md) — architectural and functional
  decisions with rationale.
- [`solutions.md`](.cline/memory/solutions.md) — verified fixes for known
  problems.
- [`current-state.md`](.cline/memory/current-state.md) — implementation status,
  limitations and outstanding work.



