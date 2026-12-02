import pandas as pd
from pathlib import Path

output = Path("phase2_output")

for name in ["clean_trades", "clean_quotes"]:
    csv_file = output / f"{name}.csv"
    parquet_file = output / f"{name}.parquet"

    df = pd.read_csv(csv_file)

    df["timestamp"] = pd.to_datetime(
        df["timestamp"], utc=True
    ).dt.tz_convert("Asia/Amman")

    df.to_parquet(parquet_file, index=False)

    result = pd.read_parquet(parquet_file)

    print("Dataset:", name)
    print("Rows:", len(result))
    print("CSV size:", csv_file.stat().st_size, "bytes")
    print("Parquet size:", parquet_file.stat().st_size, "bytes")
    print("Data types:")
    print(result.dtypes)
    print("Row count match:", len(df) == len(result))
    print("-" * 40)
