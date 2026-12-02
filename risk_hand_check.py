import pandas as pd
import math

passed = 0
total = 0

for name in ["trades", "quotes"]:
    raw = pd.read_parquet(
        f"phase2_output/clean_{name}.parquet"
    )
    raw["timestamp"] = pd.to_datetime(raw["timestamp"])

    if name == "quotes":
        raw["metric"] = raw["ask_price"] - raw["bid_price"]
    else:
        raw["metric"] = raw["price"]

    df = pd.read_csv(
        f"phase2_output/{name}_risk_analysis.csv"
    )
    df["timestamp"] = pd.to_datetime(df["timestamp"])

    sample = df[df["symbol"] == "APCT"].iloc[15:20]

    print("\nDataset:", name)
    print("Time      Expected     Actual       Match")

    for _, row in sample.iterrows():
        end = row["timestamp"]
        values = []

        for i in range(15):
            start = end - pd.Timedelta(minutes=i)
            stop = start + pd.Timedelta(minutes=1)

            records = raw[
                (raw["symbol"] == row["symbol"]) &
                (raw["timestamp"] >= start) &
                (raw["timestamp"] < stop)
            ]["metric"]

            if len(records):
                values.append(sum(records) / len(records))

        expected = sum(values) / len(values)
        actual = row["rolling_avg_15min"]

        match = math.isclose(
            expected, actual, abs_tol=1e-9
        )

        passed += int(match)
        total += 1

        print(f"{end:%H:%M}     {expected:.6f}     "
              f"{actual:.6f}     {match}")

print("\nPassed:", passed, "/", total)
