import pandas as pd
from pathlib import Path

for name in ["clean_trades", "clean_quotes"]:
    df = pd.read_parquet(f"phase2_output/{name}.parquet")

    df["date"] = pd.to_datetime(df["timestamp"]).dt.strftime("%Y-%m-%d")

    output = f"phase2_output/date_partitioned/{name}"

    for date, group in df.groupby("date"):
        folder = Path(output) / f"date={date}"
        folder.mkdir(parents=True, exist_ok=True)

        group.drop(columns=["date"]).to_parquet(
            folder / "data.parquet", index=False
        )

    result = pd.read_parquet(output)

    print("Dataset:", name)
    print("Partition by: date")
    print("Number of partitions:", df["date"].nunique())
    print("Original rows:", len(df))
    print("Partitioned rows:", len(result))
    print("Row count match:", len(df) == len(result))
    print("-" * 40)
