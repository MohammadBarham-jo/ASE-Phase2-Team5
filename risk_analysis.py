import pandas as pd

trades = pd.read_parquet("phase2_output/clean_trades.parquet")
quotes = pd.read_parquet("phase2_output/clean_quotes.parquet")

quotes["spread"] = quotes["ask_price"] - quotes["bid_price"]

for name, df, metric in [
    ("trades", trades, "price"),
    ("quotes", quotes, "spread")
]:
    df["timestamp"] = pd.to_datetime(df["timestamp"])
    results = []

    for symbol, group in df.groupby("symbol"):
        group = group.sort_values("timestamp")

        data = group.set_index("timestamp")[metric]
        data = data.resample("1min").mean()

        result = data.to_frame("value")

        result["rolling_avg_15min"] = data.rolling(
            "15min", min_periods=1
        ).mean()

        result["gap_flag"] = data.isna()

        mean = data.mean()
        std = data.std()

        result["anomaly_flag"] = (
            (data - mean).abs() > 3 * std
        )

        result["symbol"] = symbol
        results.append(result.reset_index())

    final = pd.concat(results, ignore_index=True)

    final.to_csv(
        f"phase2_output/{name}_risk_analysis.csv",
        index=False
    )

    print("Dataset:", name)
    print("Total minute buckets:", len(final))
    print("Detected gaps:", final["gap_flag"].sum())
    print("Detected anomalies:", final["anomaly_flag"].sum())
    print(final.head(10).to_string(index=False))
    print("-" * 60)
