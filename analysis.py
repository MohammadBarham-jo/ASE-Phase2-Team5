import pandas as pd

trades = pd.read_csv("phase2_output/clean_trades.csv")
quotes = pd.read_csv("phase2_output/clean_quotes.csv")

# Query 1: Trading activity by symbol
trades["trade_value"] = trades["price"] * trades["quantity"]

q1 = trades.groupby("symbol").agg(
    trade_count=("trade_id", "count"),
    average_price=("price", "mean"),
    total_quantity=("quantity", "sum"),
    total_value=("trade_value", "sum")
).round(3)

# Query 2: Average bid-ask spread by symbol
quotes["spread"] = quotes["ask_price"] - quotes["bid_price"]

q2 = quotes.groupby("symbol").agg(
    average_spread=("spread", "mean"),
    quote_count=("quote_id", "count")
).round(4)

# Display results
print("QUERY 1: Trading Activity")
print(q1.to_string())

print("\nQUERY 2: Bid-Ask Spread")
print(q2.to_string())

# Save results
q1.to_csv("phase2_output/trading_analysis.csv")
q2.to_csv("phase2_output/spread_analysis.csv")
