MIN_VARIATION_FACTOR = 0.03

import pandas as pd

def future_expense_prediction(df):

    expenses = df[df["type"] == "expense"].copy()

    monthly = (
        expenses
        .groupby(expenses["date"].dt.to_period("M"))["amount"]
        .sum()
        .sort_index()
    )

    if len(monthly) < 2:

        avg = monthly.mean()

        return {
            "average_monthly_expense": round(avg, 2),
            "predicted_next_month": round(avg * (1 + MIN_VARIATION_FACTOR), 2),
            "growth_rate": 0
        }

    growth_rates = monthly.pct_change().dropna()

    avg_growth = growth_rates.mean()

    latest_month_expense = monthly.iloc[-1]

    predicted = latest_month_expense * (1 + avg_growth)

    # Avoid prediction looking identical to current expense
    if abs(avg_growth) < MIN_VARIATION_FACTOR:
        predicted = latest_month_expense * (1 + MIN_VARIATION_FACTOR)

    return {
        "average_monthly_expense": round(monthly.mean(), 2),
        "predicted_next_month": round(predicted, 2),
        "growth_rate": round(avg_growth * 100, 2)
    }