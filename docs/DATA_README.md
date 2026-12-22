# Mono-fix or Poly-fix? — Replication Package (Data)

Data artifact accompanying the paper *"Mono-fix or Poly-fix? An Empirical Study
of Bug Localization Beyond Single-Language Benchmarks"* (A Eashaan Rao, Sridhar
Chimalakonda, Indian Institute of Technology Tirupati). It is published together
with the companion **code artifact** (`polyglot_bl_code_artifact.zip`) in one
Zenodo record: [10.5281/zenodo.25469010](https://doi.org/10.5281/zenodo.25469010).

Paths are relative to the repository root. Unpack this archive into the
unpacked code artifact (see the code artifact's `README.md`, Section 1) and the
scripts find every file without edits. `SHA256SUMS` and `MANIFEST.tsv` list
every file.

## Overview

| Path | Files | Size | Contents |
|---|---|---|---|
| `data/processed/` | 2 | 60 MB | inputs: BeetleBox bug reports and project metadata |
| `data/obj2/beetlebox_removed/` | 6 | 11 MB | input: the bugs BeetleBox removed because their report names a fixed file |
| `data/obj2/*.parquet`, `fix_files_long.csv` | 5 | 6 MB | Step 0: fix-commit file lists, the classification of every bug, removed bugs |
| `data/obj2/universe/` | 4,227 | 2.4 GB | one file table per pre-fix snapshot, with parse status |
| `data/obj2/locagent/` | — | 8 MB | LocAgent input instances, as exported |
| `data/obj2/swerank/` | ~11,500 | 0.7 GB | SweRank retrieval / reranking outputs, candidate lists, coverage, determinism checks |
| `results/obj2/scores/` | 264 | 1.8 GB | every score file of every technique and variant, with its run manifest |
| `results/obj2/eval/` | 3 | 5 MB | per-bug and per-ground-truth-file evaluation (the single evaluator's output) |
| `results/obj2/stats/` | 17 | 4 MB | statistics behind the paper's tables and figures |
| `results/obj2/locagent/` | 25 | 0.4 GB | LocAgent outputs and trajectories, contamination probes |
| `results/obj2/annotation/` | 43 | 1 MB | classification agreement round and tangling audit (sheets, returns, reports) |
| `results/obj2/prevalence/`, `removed/`, `rq1_all13_*`, `bug_classification.csv`, `boundary_sensitivity.csv` | — | 2 MB | RQ1 outputs |
| `results/obj2/logs/` | 122 | 49 MB | run logs |

## Inputs

**`data/processed/bug_reports_clean.parquet`** (57,214 rows, 98 projects) —
BeetleBox bug reports (Chakraborty et al., *BLAZE*, TSE 2025), reshaped; the same
file as in the data artifact of our earlier study. The study uses six projects
(and 13 for the RQ1 extension); projects are filtered by the scripts. Columns:
`repo_name, bug_id, bug_report_text, ground_truth_files, creation_date, fix_date,
pre_fix_commit_sha, fix_commit_sha, language, source_dataset, bug_report_url, fix_url`.

**`data/processed/project_metadata.parquet`** (98 rows) — one row per project.

**`data/obj2/beetlebox_removed/BeetleBoxRemoved/`** — Hugging Face `datasets`
dictionary (`train`, `test`) of the bugs BeetleBox excluded; input of
`Scripts/removed_bugs.py`.

The repositories themselves are not included: `docs/repositories.csv` in the code
artifact lists clone URLs and commits.

## Step 0 and RQ1

| File | Rows | Key columns |
|---|---|---|
| `data/obj2/fix_files_raw.parquet` | 4,995 | `repo_name, bug_id, fix_commit_sha, pre_fix_commit_sha, commit_recovered, n_parents, files_raw, gt_files, gt_covered_by_commit` |
| `data/obj2/fix_files_long.csv` | — | one row per (bug, changed file) |
| `data/obj2/bug_classification.parquet` (and `results/obj2/bug_classification.csv`) | 4,995 | `class` (`Mono-fix`, `Poly-fix`, `Other-fix`, `Excluded`), `keep` (primary-anchored; 3,594 bugs), `primary_language, languages, secondary_languages`, grain flags `grain_headline / grain_broad / grain_strict`, `boundary_flags, tangled_flag, ruleset_version` (0.2.0) |
| `data/obj2/removed_bugs.parquet` | 1,226 | removed bugs, classified with the same rules, and their test-window membership `test_fold1 / test_fold2` |

`grain_headline` is the data-format grain, `grain_broad` the grain of the main
analysis, `grain_strict` requires two programming languages. The rules:
`docs/CLASSIFICATION_RULES.md` (code artifact).

## File universe

`data/obj2/universe/<owner>_<name>/<pre_fix_commit_sha>.parquet` — every file of
the snapshot every technique ranks. Columns: `path, blob_sha, ext, size, is_text,
in_ruleset, language, category, parse_status, n_units, parseable`. `parse_status`
records what the project-language parser (Python `ast`, tree-sitter-java) does
with the file: `ok`, `ok_nofunc` (parsed, no function), `no_parser` (not a
primary-language file), `parse_error`, `binary`, `too_large`; universe **R** =
`is_text & in_ruleset`, universe **T** = `is_text`.

## Score files

`results/obj2/scores/<TECH>/fold<F>/seed<S>/<owner>_<name>.parquet` — columns
`bug_id, path, score`, one row per scored file per test bug — and next to it
`<owner>_<name>.json`, the run manifest (`git_head, versions, technique, project,
fold, seed, wall_time_sec, split, test_bug_ids, config, run_info`).

| `TECH` | What |
|---|---|
| `BM25` | classical retrieval, every text file |
| `BLAZE` | BLAZE, original configuration |
| `BLAZE_ALL`, `BLAZE_NP` | BLAZE trained on all text files; BLAZE on the no-primary bugs |
| `FLIM` | FLIM; the evaluator's `parse` view is FLIM-strict, the `all` view FLIM-fallback |
| `LocAgent`, `LocAgentRep` | LocAgent (Python projects); repeated runs for run-to-run variation |
| `SweRank`, `SweRankEmbed` | SweRank (retriever + reranker) and its retriever alone (Python projects) |
| `SweRankAll`, `SweRankEmbedAll`, `SweRankEmbedAllCap10`, `SweRankNonPy`, `SweRankEmbedNonPy`, `SweRankEmbedPyTest` | RQ5: SweRank with its corpus extended to every text file, and the isolating ablations |
| `HybridFLIM`, `HybridSweRank`, `HybridLocAgent` | diagnostic variant: rank fusion with BM25 for files the technique cannot represent |
| `CoChangeFLIM`, `CoChangeSweRank`, `CoChangeLocAgent` | diagnostic variant: change coupling from pre-report history |

Seeds: BLAZE and FLIM use seed 13 on every project and fold, plus seeds 42 and
2027 on three projects (fold 1); BM25 and the LLM techniques use seed 0, and the
LocAgent repeats (`LocAgentRep`) seeds 1 and 2.

## Evaluation and statistics

`results/obj2/eval/per_bug.parquet` (161,736 rows) — one row per (`tech, view,
universe, gt_filter, fold, seed, bug_id`): `study_class, poly_type, source`
(kept / removed), `n_cand, n_gt, n_gt_reach, first_rank, rr, ap, top1, top5,
top10, cfr10, ap10, rr10`, and the same metrics on the primary-language and on
the secondary ground-truth files. `view` ∈ {`all`, `parse`}, `universe` ∈ {`R`,
`T`}, `gt_filter` ∈ {`all`, `no_tests`}. Ranks are expected ranks under random
tie-breaking. `study_class` ∈ {`Mono-fix`, `Poly-fix`, `Poly-tier3`,
`No-primary`}; `source` ∈ {`kept`, `removed`, `no_primary`}.

`results/obj2/eval/per_gt.parquet` (277,688 rows) — one row per ground-truth
file: `path, ext, language, category, parse_status, is_primary, is_test, rank`.

`results/obj2/stats/` — output of `Scripts/analysis/obj2_stats.py`
(`rq3_*.csv, rq4_*.csv, decomposition.csv, seed_spread.csv, split_composition.csv,
stats_report.md`) and of the `review_checks*.py` scripts (`*.json`, numbers quoted
in the text).

## LocAgent and SweRank outputs

`data/obj2/locagent/instances_*/` — our test bugs in LocAgent's input format
(`Scripts/locagent/export_instances.py`). `results/obj2/locagent/<run>/` —
`loc_outputs.jsonl`, `merged_loc_outputs_mrr.jsonl` (LocAgent's ranked files),
`loc_trajs.jsonl` (agent trajectories), `args.json`, `contamination_probe.csv`.
Runs: `pilot_fold1` (localstack) and `fold1_rest` together form fold 1; `fold2`;
`variance_fold1_rep{1,2}` are the repeats. LocAgent's debug logs (0.6 GB) are
omitted. Paths inside `args.json` and the logs are those of the machine the runs
were made on.

`data/obj2/swerank/` — `retrieval*/`, `rerank*/` (per-bug outputs of each stage
and corpus variant), `candidates/`, `coverage/`, `rerun/`,
`determinism_fold*.json`, `verify_fold1.json`.

## Annotation

`results/obj2/annotation/human/` — two-person classification agreement round on
50 bugs (protocol: `docs/ANNOTATION_PROTOCOL.md`): handouts, both annotators'
returned sheets, key, disagreements, reconciliation, `agreement_report.md`.
`results/obj2/annotation/tangling/` — the tangling audit (48 test bugs, 175 files).
`results/obj2/annotation/v2/` — the version-2 sample (stratified over all 4,995
bugs, `Scripts/make_annotation_sample_v2.py`) and its first scoring, before the
human round.

## Not included

| Excluded | Size | Regenerate with |
|---|---|---|
| Project clones | ~5 GB | `docs/repositories.csv` |
| Trained BLAZE / FLIM models | 21 GB | `Scripts/run_full.sh` (available from the authors on request) |
| LocAgent indexes | 77 GB | `Scripts/locagent/build_indexes.py` |
| SweRank temporary files | 1.5 GB | `Scripts/swerank/run_swerank.py` |
| Superseded runs (October 2026 pipeline, smoke tests, pilots under an earlier learning-rate rule) | — | not used in the paper; see `docs/PROVENANCE.md` |

## Loading

```python
import pandas as pd
cls = pd.read_parquet("data/obj2/bug_classification.parquet")
kept = cls[cls.keep]                                 # 3,594 primary-anchored bugs
pb = pd.read_parquet("results/obj2/eval/per_bug.parquet")
main = pb[(pb.universe == "R") & (pb.gt_filter == "all") & (pb.source == "kept")]
print(main.groupby(["tech", "view", "study_class"]).ap.mean().unstack())
```

## Licence

CC BY 4.0. The bug reports derive from BeetleBox and remain subject to its terms;
cite BeetleBox (Chakraborty et al., TSE 2025) together with this package.
