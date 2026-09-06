# Mono-fix or Poly-fix? — Replication Package

Replication package for the paper

> **Mono-fix or Poly-fix? An Empirical Study of Bug Localization Beyond Single-Language Benchmarks**
> A Eashaan Rao and Sridhar Chimalakonda, Indian Institute of Technology Tirupati.
> Submitted to *The Journal of Systems and Software*.

- Code: <https://github.com/eashaan-rao/polyglot-bug-localization>
- Archived package (code + data): [10.5281/zenodo.25469010](https://doi.org/10.5281/zenodo.25469010)

A fix is **Mono-fix** if the files it changes belong to one language and
**Poly-fix** if they belong to several (for example Java source plus a YAML test
spec or an XML changelog). The study classifies the fixes of 4,995 BeetleBox bugs
from six Java and Python projects (RQ1), measures which changed files each
technique can represent (RQ2), and compares five bug-localization techniques —
BM25, BLAZE, FLIM, LocAgent and SweRank — on Mono-fix and Poly-fix bugs (RQ3),
against the classical baseline (RQ4), and with the reach of the parser-dependent
techniques extended (RQ5, exploratory).

---

## 1. The two archives

The package is archived on Zenodo ([10.5281/zenodo.25469010](https://doi.org/10.5281/zenodo.25469010)) as two zip files. The code is also on GitHub; the data (about 5 GB) is only in the data archive.

| Archive | Size | Contents |
|---|---|---|
| `polyglot_bl_code_artifact.zip` | < 10 MB | this repository: code, documentation, environment specifications, the paper's generated tables and figures, the supplementary material and replication tables (PDF) |
| `polyglot_bl_data_artifact.zip` | ~5 GB | inputs, the classification of every bug, per-snapshot file tables with parse status, LocAgent and SweRank intermediate outputs, every score file with its run manifest, the evaluation, statistics and annotation material — see its `DATA_README.md` |

Both use repository-relative paths. Unpack the data archive **into** the code folder:

```bash
unzip polyglot_bl_code_artifact.zip
unzip polyglot_bl_data_artifact.zip
(cd polyglot_bl_data_artifact && sha256sum -c --quiet SHA256SUMS)   # optional integrity check
cp -r polyglot_bl_data_artifact/data polyglot_bl_data_artifact/results polyglot_bl_code_artifact/
cd polyglot_bl_code_artifact
```

Each archive contains `SHA256SUMS` (one line per file) and `MANIFEST.tsv`.
`python Scripts/make_artifact.py` rebuilds both archives from a working tree.

## 2. Quick start: regenerate the paper's tables and figures (CPU, minutes)

Every table and figure is generated from stored outputs; no model is run.

```bash
python3.12 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt          # see Section 4 for the GPU build of torch

python Scripts/analysis/paper_tables.py    # -> paper/tables/tab_*.tex
python Scripts/analysis/paper_figures.py   # -> paper/figures/fig_*.pdf/png
python Scripts/analysis/table_rq1all.py    # -> paper/tables/tab_rq1_all13.tex
```

To recompute the statistics behind them from the per-bug evaluation
(`results/obj2/eval/per_bug.parquet`), run first:

```bash
python Scripts/evaluate.py                 # score files -> results/obj2/eval/ (CPU, ~15 min)
python Scripts/analysis/obj2_stats.py      # -> results/obj2/stats/*.csv, stats_report.md (CPU, ~1 h)
python Scripts/analysis/review_checks.py   # and review_checks2/3/5/6.py -> results/obj2/stats/*.json
```

`Scripts/evaluate.py` is the single evaluator: every technique writes only a
score per (bug, file), and all metrics come from this one script.

## 3. Where each result in the paper comes from

| Paper element | Produced by | From |
|---|---|---|
| Fig. 1 study design | `Scripts/analysis/make_study_design.py` | `paper/figures/study_design.drawio` |
| RQ1 prevalence by grain; Supplement prevalence sensitivity | `Scripts/prevalence_report.py`, `Scripts/boundary_sensitivity.py` | `data/obj2/bug_classification.parquet` |
| RQ1 over all 13 eligible projects (Supplement) | `Scripts/rq1_all_projects.py` → `Scripts/analysis/table_rq1all.py` | BeetleBox reports + clones of the 13 projects |
| RQ2 reach (which ground-truth files each technique can represent) | `Scripts/universe.py` (parse status) + `Scripts/evaluate.py` (`per_gt.parquet`) | per-snapshot file tables |
| Fig. 2 effects; RQ3 / RQ4 tables (`tab_rq3_project`, `tab_rq3_models`, `tab_rq3_python`, `tab_rq4`, `tab_rq4_project`) | `Scripts/analysis/obj2_stats.py` → `paper_tables.py`, `paper_figures.py` | `results/obj2/eval/per_bug.parquet` |
| Fig. 3 decomposition (`tab_decomp`) | `Scripts/analysis/review_checks.py` → `paper_figures.py` | `results/obj2/eval/per_gt.parquet` |
| Robustness conditions R1–R6 (`tab_sensitivity`, `fig_sensitivity`) | `obj2_stats.py` → `paper_tables.py`, `paper_figures.py` | as above |
| RQ5 and diagnostic variants (`tab_variants`): hybrid, co-change, SweRank on all text files | `Scripts/analysis/hybrid_fusion.py`, `cochange.py`, `Scripts/swerank/extend_corpus.py`, then `append_eval.py` | stored score files |
| Learning rates, seeds, run-to-run variation (`tab_lr`, `tab_seeds`) | `paper_tables.py` | run manifests `results/obj2/scores/*/fold*/seed*/*.json` |
| Numbers quoted in the text | `Scripts/analysis/review_checks*.py` | → `results/obj2/stats/review_checks*.json` |
| Classification agreement (κ) | `Scripts/annotation_workbook.py`, `Scripts/score_annotation.py` | `results/obj2/annotation/human/` |
| Tangling audit | `Scripts/tangling_workbook.py` | `results/obj2/annotation/tangling/` |
| `hand_*.tex` tables | written by hand from the outputs above | — |

## 4. Environments

The runs used four virtual environments; their exact package lists are in `envs/`.

| Environment | Python | Used for | Spec |
|---|---|---|---|
| main | 3.12 | everything except the two LLM techniques: data preparation, BM25, BLAZE, FLIM, evaluation, statistics, figures | `requirements.txt` (pinned); exact: `envs/main_freeze.txt` |
| LocAgent | 3.12 | LocAgent's index building and agent loop | `third_party/LocAgent/requirements.txt`, litellm 1.52.1 → 1.53.1 (the only change); exact: `envs/locagent_freeze.txt` |
| vLLM | 3.12 | serving LocAgent's model (`vllm==0.10.1.1`) | `envs/vllm_freeze.txt` |
| SweRank | 3.11 | SweRank retriever and reranker, the authors' pinned versions | `third_party/SweRank` requirements; exact: `envs/swerank_freeze.txt` |

`torch` was a CUDA 12.6 build (`torch==2.8.0+cu126`) in the main environment;
for a GPU, install a CUDA-matched build from <https://pytorch.org/get-started/locally/>
before `pip install -r requirements.txt`. The shell drivers read the interpreter
from `$PY` (main) and, in `Scripts/swerank/`, `$OBJ1_PY` (main) — e.g.
`PY=.venv/bin/python bash Scripts/run_full.sh`.

Hardware: one shared NVIDIA L40 (48 GB). BM25, evaluation and statistics need no GPU.

## 5. Pinned external resources

**Repositories.** The six study projects and the seven further projects of the
13-project RQ1 analysis, with clone URLs and the commit checked out, are listed in
`docs/repositories.csv`. Clone each at full depth into
`data/repos/<java|python>/<owner>_<name>/` (study projects) or
`data/repos_extra/...` (the seven others). Every experiment checks out the pre-fix
commit of each bug, so later upstream commits do not matter.

**Third-party code** (run unmodified, not included; clone into `third_party/`):

| Package | Commit |
|---|---|
| LocAgent — <https://github.com/gersteinlab/LocAgent> | `4935b557326c154bad8e8dcf3747cc8d32d1f387` |
| SweRank — <https://github.com/SalesforceAIResearch/SweRank> | `d3df5088485eda13c7eebfcd6250052fd276f1a3` |

**Models** (Hugging Face):

| Technique | Model | Revision |
|---|---|---|
| BLAZE | `codesage/codesage-small` (fully fine-tuned) | `4d2a4f3fa73a3c8a4dd59dba2712202f1f54e109` |
| FLIM | `microsoft/codebert-base` (fine-tuned) | `3b0952feddeffad0063f274080e3c23d75e7eb39` |
| LocAgent | `czlll/Qwen2.5-Coder-7B-CL` (bf16, served by vLLM) | `28e5a47fc0436a8bd18999262eea7e0464341c23` |
| SweRank | `Salesforce/SweRankEmbed-Small` (retriever) | `745d2a06103a66d3cfa600aa52fc0d3523010daa` |
| SweRank | `Salesforce/SweRankLLM-Small` (reranker) | `5f124b0dd0bb916d5919aa6f81b5b7817f7c991d` |

Every run writes a manifest next to its score file
(`results/obj2/scores/<TECH>/fold<F>/seed<S>/<project>.json`) with the git head,
package versions, configuration, split sizes, selected learning rate, epochs and
wall time.

## 6. Full pipeline

Steps in the order they were run. All scripts resolve paths from the repository
root (`Scripts/paths.py`).

```bash
# Step 0 - fix commits and classification (CPU, minutes; needs data/repos/)
python Scripts/extract_fix_commits.py     # -> data/obj2/fix_files_raw.parquet
python Scripts/classify_bugs.py           # frozen ruleset 0.2.0 -> data/obj2/bug_classification.parquet
python Scripts/removed_bugs.py            # bugs BeetleBox removed -> data/obj2/removed_bugs.parquet

# RQ1 (CPU)
python Scripts/prevalence_report.py
python Scripts/boundary_sensitivity.py
python Scripts/rq1_all_projects.py        # needs data/repos_extra/

# File universe: one table per pre-fix snapshot, with parse status (CPU; once)
python Scripts/universe.py

# Techniques: BM25 (CPU), BLAZE and FLIM (GPU), resumable; LocAgent and SweRank
bash Scripts/run_full.sh                  # BM25, FLIM, BLAZE, BLAZE_ALL; LocAgent via Scripts/locagent/
bash Scripts/run_followup.sh
python Scripts/swerank/run_swerank.py retrieve --fold 1   # then rerank, scores (SweRank venv); see Scripts/swerank/*.sh

# Evaluation, diagnostic variants, statistics, tables (Section 2)
python Scripts/evaluate.py
python Scripts/analysis/hybrid_fusion.py
python Scripts/analysis/cochange.py && python Scripts/analysis/append_eval.py CoChangeFLIM CoChangeSweRank CoChangeLocAgent
python Scripts/analysis/obj2_stats.py
```

Time-ordered split, folds and purging: `Scripts/bugs.py`. Learning-rate
selection: `Scripts/lr_select.py`. Seeding: `Scripts/repro.py`. Re-scoring with a
saved model: `Scripts/rescore.py`.

## 7. Repository layout

```
Scripts/              pipeline (Section 6); analysis/ = statistics, tables, figures
  locagent/ swerank/  adapters for the two LLM techniques (third-party code unmodified)
  _obj1_reference/    scripts of our earlier study that some modules derive from (reference only)
src/                  BM25 (bm25.py), BLAZE (blaze/wp.py), FLIM (flim/), shared parser (parsing.py)
docs/                 CLASSIFICATION_RULES (the frozen ruleset), ANNOTATION_PROTOCOL,
                      PROVENANCE (which run produced which result), THREATS_TO_VALIDITY,
                      GLOSSARY, PROJECT_SELECTION, repositories.csv
envs/                 exact package lists of the four environments
paper/tables/, paper/figures/      generated tables and figures as used in the paper
paper/supplement.pdf               supplementary material
paper/replication_tables.pdf       further tables (R-numbered) referred to by the paper
```

`Scripts/retrieval_recall_by_class.py` is not part of the reported pipeline
(an earlier design, superseded; see `docs/PROVENANCE.md`). The scripts in
`Scripts/_obj1_reference/` are kept for reference only: they use the earlier
study's paths and modules and are not run here.

## 8. Not included

| Not included | Size | How to obtain |
|---|---|---|
| Project clones | ~5 GB | `docs/repositories.csv` |
| Trained BLAZE / FLIM models | 21 GB | retrain with `Scripts/run_full.sh`; available from the authors on request. Saved models reproduce the stored scores (rank correlation ≥ 0.9999, `Scripts/rescore.py --verify`) |
| LocAgent indexes | 77 GB | `Scripts/locagent/build_indexes.py` |
| Third-party code and model weights | — | Section 5 |

## 9. Licence and citation

Code: MIT (`LICENSE`). Data archive: CC BY 4.0; the bug reports derive from the
BeetleBox dataset (Chakraborty et al., *BLAZE*, TSE 2025) and remain subject to its
terms. Please cite the paper; citation metadata is in `CITATION.cff`.
