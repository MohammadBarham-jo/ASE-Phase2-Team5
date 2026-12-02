import pandas as pd
from pathlib import Path

base = Path(__file__).resolve().parent
output = base / "phase2_output"
output.mkdir(exist_ok=True)

summary = []
rejected_rows = []


def clean_data(filename, id_column, numeric_columns):

    path = base / "data" / filename

    df = pd.read_csv(path)
    before = len(df)

    reasons = pd.Series("", index=df.index)

    def reject(mask, reason):
        mask = mask.fillna(False)
        reasons.loc[mask] += reason + "; "

    # 1. Missing values
    missing = df.isna().any(axis=1)
    reject(missing, "Missing value")

    # 2. Duplicate IDs
    duplicates = df.duplicated(subset=[id_column], keep="first")
    reject(duplicates, "Duplicate ID")

    # 3. Timestamp validation
    timestamps = pd.to_datetime(
        df["timestamp"], errors="coerce", utc=True
    )

    invalid_time = timestamps.isna()
    reject(invalid_time, "Invalid timestamp")

    # 4. Numeric validation
    for column in numeric_columns:

        values = pd.to_numeric(df[column], errors="coerce")

        invalid = values.isna() | (values <= 0)

        reject(invalid, "Invalid " + column)

    # 5. Quote price validation
    if filename == "quotes.csv":

        bid = pd.to_numeric(df["bid_price"], errors="coerce")
        ask = pd.to_numeric(df["ask_price"], errors="coerce")

        reject(ask < bid, "Ask price below bid price")

    # 6. Separate accepted and rejected rows
    rejected = df[reasons != ""].copy()
    rejected["source_file"] = filename
    rejected["rejection_reason"] = reasons[reasons != ""]

    clean = df[reasons == ""].copy()

    # Explicit data type casting
    clean["timestamp"] = pd.to_datetime(
        clean["timestamp"], utc=True
    ).dt.tz_convert("Asia/Amman")

    for column in numeric_columns:
        clean[column] = pd.to_numeric(
            clean[column], errors="raise"
        )

    clean["symbol"] = clean["symbol"].astype("string")

    if "side" in clean.columns:
        clean["side"] = clean["side"].astype("string")

    print("\nClean data types:")
    print(clean.dtypes)


    rejected_rows.append(rejected)

    # 7. Save clean data
    clean.to_csv(
        output / ("clean_" + filename),
        index=False
    )

    # 8. Data quality summary
    report = {
        "File": filename,
        "Rows Before": before,
        "Rows After": len(clean),
        "Rejected Rows": len(rejected),
        "Missing Rows": int(missing.sum()),
        "Duplicate IDs": int(duplicates.sum()),
        "Invalid Timestamps": int(invalid_time.sum()),
        "Quality Rate (%)": round(
            len(clean) / before * 100, 2
        ) if before else 0
    }

    summary.append(report)

    print("\n" + "=" * 45)
    print("DATA QUALITY REPORT:", filename)
    print("=" * 45)

    for key, value in report.items():
        print(f"{key}: {value}")


# Clean trades dataset
clean_data(
    "trades.csv",
    "trade_id",
    ["price", "quantity"]
)

# Clean quotes dataset
clean_data(
    "quotes.csv",
    "quote_id",
    ["bid_price", "ask_price", "bid_size", "ask_size"]
)

# Save rejected rows
rejected_df = pd.concat(
    rejected_rows,
    ignore_index=True
)

rejected_df.to_csv(
    output / "rejected_rows.csv",
    index=False
)

# Save quality summary
summary_df = pd.DataFrame(summary)

summary_df.to_csv(
    output / "data_quality_summary.csv",
    index=False
)

print("\n" + "=" * 45)
print("FINAL SUMMARY")
print("=" * 45)

print(summary_df.to_string(index=False))

print("\nTotal rejected rows:", len(rejected_df))
print("Output folder:", output)
print("Data curation completed successfully.")