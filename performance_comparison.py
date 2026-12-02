"""S7: Reconstructed Phase 2 benchmark, not the original EC2 script.
Run after data_curation.py and parquet_conversion.py.
Measures full local file reads with pandas, five times per format.
"""
from pathlib import Path
from statistics import median
from time import perf_counter

import pandas as pd

BASE = Path(__file__).resolve().parent
OUTPUT = BASE / "phase2_output"
RUNS = 5


def timed_read(reader, path):
    start = perf_counter()
    frame = reader(path)
    elapsed = perf_counter() - start
    return elapsed, len(frame)


def main():
    print("S7 - CSV vs Parquet Performance")
    print(f"Median of {RUNS} full reads per format (local files)")
    print("=" * 60)
    all_match = True
    for name in ("clean_trades", "clean_quotes"):
        csv_path = OUTPUT / f"{name}.csv"
        parquet_path = OUTPUT / f"{name}.parquet"
        if not csv_path.is_file() or not parquet_path.is_file():
            raise SystemExit("Missing input files. Run data_curation.py and "
                             "parquet_conversion.py first.")

        times = {"CSV": [], "Parquet": []}
        counts = {"CSV": [], "Parquet": []}
        readers = {"CSV": (pd.read_csv, csv_path),
                   "Parquet": (pd.read_parquet, parquet_path)}
        # Alternate read order to reduce systematic ordering effects.
        for i in range(RUNS):
            order = ("CSV", "Parquet") if i % 2 == 0 else ("Parquet", "CSV")
            for fmt in order:
                elapsed, rows = timed_read(*readers[fmt])
                times[fmt].append(elapsed)
                counts[fmt].append(rows)

        csv_time = median(times["CSV"])
        parquet_time = median(times["Parquet"])
        match = len(set(counts["CSV"] + counts["Parquet"])) == 1
        all_match &= match
        print(f"\nDataset: {name}")
        print("CSV rows:", counts["CSV"][0])
        print("Parquet rows:", counts["Parquet"][0])
        print(f"CSV time: {csv_time:.6f} seconds")
        print(f"Parquet time: {parquet_time:.6f} seconds")
        print("Row count match:", match)
        print(f"Speedup: {csv_time / parquet_time:.2f} x")
        print("-" * 60)
    if not all_match:
        raise SystemExit("S7 failed: inconsistent row counts.")


if __name__ == "__main__":
    main()
