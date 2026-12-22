# Mono-fix or Poly-fix? Replication Package

Replication package for the paper

> **Mono-fix or Poly-fix? An Empirical Study of Bug Localization Beyond Single-Language Benchmarks**
> A Eashaan Rao and Sridhar Chimalakonda, Indian Institute of Technology Tirupati, India.
> Submitted to *The Journal of Systems and Software*.

- DOI of this record: [10.5281/zenodo.25469010](https://doi.org/10.5281/zenodo.25469010)
- Code repository: <https://github.com/eashaan-rao/polyglot-bug-localization>

## What the study does

Bug localization techniques are usually evaluated with only the source files of
a project's main language as ground truth. Many fixes also change configuration,
schema, build and test files, or files in other languages. We call a fix
**Mono-fix** if the files it changes belong to one language and **Poly-fix** if
they belong to several. We classify the fixes of 4,995 BeetleBox bugs from six
Java and Python projects. Then we compare five techniques (BM25, BLAZE, FLIM,
LocAgent and SweRank) on Mono-fix and Poly-fix bugs.

## Files in this record

| File | Size | Contents |
|---|---|---|
| `polyglot_bl_code_artifact.zip` | 2.0 MB (151 files) | Code, documentation (classification rules, annotation protocol, provenance), environment specifications, the paper's generated tables and figures, the supplementary material and further replication tables (PDF) |
| `polyglot_bl_data_artifact.zip` | 4.8 GB (16,280 files, 5.4 GB unpacked) | Inputs, the classification of every bug, per-snapshot file tables with parse status, LocAgent and SweRank outputs, every score file with its run manifest, the per-bug evaluation, the statistics, and the annotation and tangling-audit material |
| `README.md` | — | This file |

Each archive has its own detailed README: `README.md` in the code archive and
`DATA_README.md` in the data archive. Each also contains `SHA256SUMS` (one line
per file) and `MANIFEST.tsv`.

## Getting started

Unpack both archives and copy the data into the code folder. All paths are
relative to the repository root, so the scripts find every file without edits.

```bash
unzip polyglot_bl_code_artifact.zip
unzip polyglot_bl_data_artifact.zip
(cd polyglot_bl_data_artifact && sha256sum -c --quiet SHA256SUMS)   # optional integrity check
cp -r polyglot_bl_data_artifact/data polyglot_bl_data_artifact/results polyglot_bl_code_artifact/
cd polyglot_bl_code_artifact
```

To regenerate the paper's tables and figures from the stored outputs (CPU only,
a few minutes, no model is run):

```bash
python3.12 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python Scripts/analysis/paper_tables.py    # -> paper/tables/
python Scripts/analysis/paper_figures.py   # -> paper/figures/
```

The code archive's `README.md` explains how to recompute the evaluation and
statistics (Section 2), which script produces each result in the paper
(Section 3), the four environments (Section 4), the pinned repositories, models
and third-party commits (Section 5), and the full pipeline (Section 6).

## Not included

| Not included | Size | How to obtain |
|---|---|---|
| Clones of the project repositories | ~5 GB | `docs/repositories.csv` in the code archive gives the clone URLs and commits |
| Trained BLAZE and FLIM models | 21 GB | Retrain with `Scripts/run_full.sh`; available from the authors on request |
| LocAgent indexes | 77 GB | `Scripts/locagent/build_indexes.py` |
| LocAgent and SweRank code and model weights | — | Public; commits and model revisions are pinned in the code archive's `README.md`, Section 5 |

## Hardware

One NVIDIA L40 (48 GB) GPU was used for BLAZE, FLIM, LocAgent and SweRank.
BM25, the evaluation, the statistics, the tables and the figures need no GPU.

## Licence

- Code (`polyglot_bl_code_artifact.zip`): MIT.
- Data (`polyglot_bl_data_artifact.zip`): CC BY 4.0.

The bug reports derive from the BeetleBox dataset (Chakraborty et al., "BLAZE:
Cross-language and cross-project bug localization via dynamic chunking and hard
example learning", IEEE TSE 51(8), 2025) and remain subject to its terms. Please
cite BeetleBox together with this package.

## Citation

If you use this package, please cite the paper and this record:

```bibtex
@misc{rao2026monofix_artifact,
  author    = {Rao, A Eashaan and Chimalakonda, Sridhar},
  title     = {Replication package: Mono-fix or Poly-fix? An Empirical Study of
               Bug Localization Beyond Single-Language Benchmarks},
  year      = {2026},
  publisher = {Zenodo},
  doi       = {10.5281/zenodo.25469010}
}
```

## Contact

A Eashaan Rao, Indian Institute of Technology Tirupati
(ORCID [0000-0001-8499-7538](https://orcid.org/0000-0001-8499-7538)).
Questions and issues: <https://github.com/eashaan-rao/polyglot-bug-localization/issues>.
