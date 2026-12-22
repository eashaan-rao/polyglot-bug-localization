"""
Build the two Zenodo archives of the replication package (as in Objective 1):

  polyglot_bl_code_artifact.zip   code, docs, environment specs, paper tables,
                                  figures and supplementary PDFs
  polyglot_bl_data_artifact.zip   inputs, derived data, score files, evaluation,
                                  statistics and model outputs

Both use repository-relative paths, so unpacking the data archive into the
unpacked code folder gives the tree the scripts expect (no path edits):

    unzip polyglot_bl_code_artifact.zip
    unzip polyglot_bl_data_artifact.zip
    cp -r polyglot_bl_data_artifact/data polyglot_bl_data_artifact/results polyglot_bl_code_artifact/

Code  = files git tracks or would track (git ls-files -co --exclude-standard)
        minus CODE_EXCLUDE, plus CODE_EXTRA (built PDFs, which .gitignore drops).
Data  = DATA_INCLUDE globs minus DATA_EXCLUDE. Superseded runs (October 2026
        pipeline, smoke tests, archived pilots; docs/PROVENANCE.md) and anything
        rebuildable from the repositories at GB scale (LocAgent indexes, SweRank
        temp files, embedding databases) are left out; trained models are left
        out by decision (21 GB; scores are shipped instead).

Each archive carries SHA256SUMS (per file) and MANIFEST.tsv; the zips' own
hashes go to <out>/SHA256SUMS.

    python Scripts/make_artifact.py                  # both, -> zenodo_upload/
    python Scripts/make_artifact.py --only code --dry-run
"""
import argparse
import fnmatch
import hashlib
import os
import subprocess
import sys
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CODE_NAME = "polyglot_bl_code_artifact"
DATA_NAME = "polyglot_bl_data_artifact"

# ------------------------------------------------------------------ code
CODE_EXCLUDE = [
    "results/*", "data/*",              # -> data artifact
    "paper/main.tex", "paper/supplement.tex", "paper/refs.bib",   # manuscript under review
    "paper/*.cls", "paper/*.sty", "paper/*.bst", "paper/thumbnails/*",
    "paper/build.sh", "paper/check_xrefs.py", "paper/highlights.txt",
    "zenodo_upload/*", "zenodo/*",
    "submission/*",                     # journal submission files (cover letter etc.)
]
CODE_EXTRA = ["paper/supplement.pdf", "paper/replication_tables.pdf"]

# ------------------------------------------------------------------ data
DATA_INCLUDE = [
    # inputs (BeetleBox-derived; see DATA_README.md)
    "data/processed/bug_reports_clean.parquet",
    "data/processed/project_metadata.parquet",
    "data/obj2/beetlebox_removed/**",
    # step 0: fix commits, classification, removed bugs
    "data/obj2/fix_files_raw.parquet",
    "data/obj2/fix_files_long.csv",
    "data/obj2/bug_classification.parquet",
    "data/obj2/removed_bugs.parquet",
    # per-snapshot file universe with parse status (Scripts/universe.py)
    "data/obj2/universe/**",
    # LocAgent inputs (exported instances) and SweRank intermediate outputs
    "data/obj2/locagent/instances*/**",
    "data/obj2/swerank/**",
    # results
    "results/obj2/**",
]
DATA_EXCLUDE = [
    "data/obj2/locagent/instances_smoke/*", "data/obj2/locagent/instances_trial/*",
    "data/obj2/swerank/tmp/*",
    # superseded: October 2026 pipeline (docs/PROVENANCE.md), smoke tests, archived pilots
    "results/obj2/diagnostics/*", "results/obj2/diagnostics_smoke/*",
    "results/obj2/*_smoke/*", "results/obj2/scores_archive/*",
    "results/obj2/stats_interim_*",
    "results/obj2/wp_cp_summary.csv", "results/obj2/tables/*", "results/obj2/figures/*",
    "results/obj2/analysis/*", "results/obj2/retrieval_recall*",
    "results/obj2/feasibility_matrix*", "results/obj2/run_*.log",
    "results/obj2/smoke_blaze_lr.log",
    "results/obj2/logs/pilot*.log", "results/obj2/logs/retrain_pilot_models.log",
    "results/obj2/locagent/trial_fold1/*",
    # LocAgent debug logs (~0.6 GB); outputs, trajectories, args and probes are kept
    "results/obj2/locagent/*.log", "results/obj2/locagent/*/*.log",
    "*/__pycache__/*", "*.pyc",
]

# already-compressed formats are stored, the rest deflated
STORE_EXT = {".parquet", ".pt", ".pdf", ".png", ".jpg", ".jpeg", ".zip", ".gz", ".arrow", ".pkl"}


def matches(path, patterns):
    return any(fnmatch.fnmatch(path, p) for p in patterns)


def code_files():
    out = subprocess.run(["git", "ls-files", "-co", "--exclude-standard", "-z"],
                         cwd=ROOT, check=True, capture_output=True).stdout.decode()
    files = [f for f in out.split("\0") if f and os.path.isfile(os.path.join(ROOT, f))]
    files = [f for f in files if not matches(f, CODE_EXCLUDE)]
    for f in CODE_EXTRA:
        if not os.path.isfile(os.path.join(ROOT, f)):
            sys.exit(f"missing {f}: build the paper first (paper/build.sh)")
        files.append(f)
    return sorted(set(files))


def data_files():
    files = set()
    for pat in DATA_INCLUDE:
        if pat.endswith("/**"):
            base = os.path.join(ROOT, pat[:-3])
            for d in sorted(__import__("glob").glob(base)):
                for dp, _, fns in os.walk(d):
                    for fn in fns:
                        files.add(os.path.relpath(os.path.join(dp, fn), ROOT))
        else:
            p = os.path.join(ROOT, pat)
            if not os.path.isfile(p):
                sys.exit(f"missing data input {pat}")
            files.add(pat)
    return sorted(f for f in files if not matches(f, DATA_EXCLUDE))


def sha256(path, buf=1 << 20):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        while chunk := fh.read(buf):
            h.update(chunk)
    return h.hexdigest()


# (source in the repository, path inside the archive): top-level READMEs
EXTRA_AT = {DATA_NAME: [("docs/DATA_README.md", "DATA_README.md")],
            CODE_NAME: []}


def build(name, files, out_dir, dry):
    total = sum(os.path.getsize(os.path.join(ROOT, f)) for f in files)
    print(f"{name}: {len(files)} files, {total / 1e9:.2f} GB uncompressed")
    if dry:
        return None
    zpath = os.path.join(out_dir, name + ".zip")
    sums, manifest = [], ["path\tbytes"]
    with zipfile.ZipFile(zpath, "w", allowZip64=True) as z:
        for i, f in enumerate(files, 1):
            src = os.path.join(ROOT, f)
            comp = zipfile.ZIP_STORED if os.path.splitext(f)[1].lower() in STORE_EXT else zipfile.ZIP_DEFLATED
            z.write(src, f"{name}/{f}", compress_type=comp, compresslevel=6 if comp else None)
            sums.append(f"{sha256(src)}  {f}")
            manifest.append(f"{f}\t{os.path.getsize(src)}")
            if i % 2000 == 0:
                print(f"  {i}/{len(files)}")
        for src, dst in EXTRA_AT[name]:
            z.write(os.path.join(ROOT, src), f"{name}/{dst}", compress_type=zipfile.ZIP_DEFLATED)
        z.writestr(f"{name}/SHA256SUMS", "\n".join(sums) + "\n")
        z.writestr(f"{name}/MANIFEST.tsv", "\n".join(manifest) + "\n")
    print(f"  -> {zpath} ({os.path.getsize(zpath) / 1e9:.2f} GB)")
    return zpath


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(ROOT, "zenodo_upload"))
    ap.add_argument("--only", choices=["code", "data"])
    ap.add_argument("--dry-run", action="store_true", help="list counts and sizes only")
    ap.add_argument("--list", action="store_true", help="print every selected path")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    built = []
    for kind, name, fn in (("code", CODE_NAME, code_files), ("data", DATA_NAME, data_files)):
        if a.only and a.only != kind:
            continue
        files = fn()
        if a.list:
            print("\n".join(files))
        built.append(build(name, files, a.out, a.dry_run))
    built = [b for b in built if b]
    if built:  # one line per zip; rebuilding a zip replaces its line
        sums_path = os.path.join(a.out, "SHA256SUMS")
        sums = {}
        if os.path.isfile(sums_path):
            for line in open(sums_path):
                if line.strip():
                    h, n = line.split(maxsplit=1)
                    sums[n.strip()] = h
        for b in built:
            sums[os.path.basename(b)] = sha256(b)
        with open(sums_path, "w") as fh:
            fh.writelines(f"{h}  {n}\n" for n, h in sorted(sums.items()))


if __name__ == "__main__":
    main()
