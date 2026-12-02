"""S8: Reconstructed Phase 2 reproducibility test, not the original EC2 script.
Runs the seven original project scripts in two fresh temporary directories.
Compares every output file by relative path and SHA-256. Original files are
not modified. No AWS uploads or resource changes are performed.
"""
import hashlib
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

BASE = Path(__file__).resolve().parent
SCRIPTS = (
    "data_curation.py",
    "analysis.py",
    "parquet_conversion.py",
    "partition_by_date.py",
    "risk_analysis.py",
    "risk_flags_check.py",
    "risk_hand_check.py",
)
DATASETS = ("trades.csv", "quotes.csv")
EXPECTED = {
    "clean_trades.csv", "clean_quotes.csv", "data_quality_summary.csv",
    "rejected_rows.csv", "trading_analysis.csv", "spread_analysis.csv",
    "clean_trades.parquet", "clean_quotes.parquet",
    "trades_risk_analysis.csv", "quotes_risk_analysis.csv",
}


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def output_manifest(folder):
    return {p.relative_to(folder).as_posix(): sha256(p)
            for p in sorted(folder.rglob("*")) if p.is_file()}


def run_pipeline(folder, run_number):
    folder.mkdir()
    (folder / "data").mkdir()
    for name in SCRIPTS:
        shutil.copy2(BASE / name, folder / name)
    for name in DATASETS:
        shutil.copy2(BASE / "data" / name, folder / "data" / name)

    print(f"\nRUN {run_number}", flush=True)
    for name in SCRIPTS:
        result = subprocess.run([sys.executable, name], cwd=folder,
                                capture_output=True, text=True, errors="replace")
        ok = result.returncode == 0
        # The original validation scripts print status instead of exiting
        # nonzero on a mismatch, so check their reported results as well.
        if name == "risk_flags_check.py":
            ok = ok and re.findall(r"Validation passed:\s*(True|False)",
                                   result.stdout) == ["True", "True"]
        if name == "risk_hand_check.py":
            ok = ok and bool(re.search(r"Passed:\s*10\s*/\s*10\b", result.stdout))
        if not ok:
            print(f"{name} : FAILED")
            print(result.stdout)
            print(result.stderr, file=sys.stderr)
            raise RuntimeError(f"Run {run_number} failed at {name}")
        print(f"{name} : SUCCESS", flush=True)

    manifest = output_manifest(folder / "phase2_output")
    missing = EXPECTED - manifest.keys()
    for name in ("clean_trades", "clean_quotes"):
        prefix = f"date_partitioned/{name}/date="
        if not any(p.startswith(prefix) and p.endswith("/data.parquet")
                   for p in manifest):
            missing.add(f"date_partitioned/{name}/date=*/data.parquet")
    if missing:
        raise RuntimeError(f"Missing expected outputs: {sorted(missing)}")
    return manifest


def main():
    print("S8 - Pipeline Reproducibility")
    try:
        for path in [BASE / s for s in SCRIPTS] + [BASE / "data" / d for d in DATASETS]:
            if not path.is_file():
                raise FileNotFoundError(path)
        with tempfile.TemporaryDirectory(prefix="ase_phase2_") as temp:
            root = Path(temp)
            first = run_pipeline(root / "run1", 1)
            second = run_pipeline(root / "run2", 2)
            differences = sorted(p for p in first.keys() | second.keys()
                                 if first.get(p) != second.get(p))
        identical = not differences
        print("\nREPRODUCIBILITY RESULTS")
        print("Run 1 files:", len(first))
        print("Run 2 files:", len(second))
        print("Differences:", len(differences))
        print("Different files:", differences)
        print("Identical outputs:", identical)
        print("Comparison method: SHA-256")
        print("S8 STATUS:", "PASSED" if identical else "FAILED")
        return 0 if identical else 1
    except (OSError, RuntimeError) as exc:
        print(f"S8 STATUS: FAILED — {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
