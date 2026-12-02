import pandas as pd
import statistics

for name in ["trades", "quotes"]:
    raw = pd.read_parquet(
        f"phase2_output/clean_{name}.parquet"
    )
    raw["timestamp"] = pd.to_datetime(raw["timestamp"])

    if name == "trades":
        raw["metric"] = raw["price"]
    else:
        raw["metric"] = raw["ask_price"] - raw["bid_price"]

    raw["minute"] = raw["timestamp"].dt.floor("min")

    df = pd.read_csv(
        f"phase2_output/{name}_risk_analysis.csv"
    )
    df["timestamp"] = pd.to_datetime(df["timestamp"])

    gaps = 0
    anomalies = 0
    mismatches = 0

    for symbol, group in raw.groupby("symbol"):
        values = group.groupby("minute")["metric"].mean()
        mean = statistics.mean(values)
        std = statistics.stdev(values)

        rows = df[df["symbol"] == symbol]

        for _, row in rows.iterrows():
            t = row["timestamp"]
            gap = t not in values.index
            anomaly = not gap and abs(values[t] - mean) > 3 * std

            gaps += int(gap)
            anomalies += int(anomaly)

            if gap != row["gap_flag"] or anomaly != row["anomaly_flag"]:
                mismatches += 1

    print("Dataset:", name)
    print("Expected gaps:", gaps)
    print("Actual gaps:", df["gap_flag"].sum())
    print("Expected anomalies:", anomalies)
    print("Actual anomalies:", df["anomaly_flag"].sum())
    print("Flag mismatches:", mismatches)
    print("Validation passed:", mismatches == 0)
    print("-" * 40)
