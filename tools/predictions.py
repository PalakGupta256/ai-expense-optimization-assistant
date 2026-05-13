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
            "predicted_next_month": round(avg, 2),
            "growth_rate": 0
        }

    growth_rates = monthly.pct_change().dropna()

    avg_growth = growth_rates.mean()

    latest_month_expense = monthly.iloc[-1]

    predicted = latest_month_expense * (1 + avg_growth)

    return {
        "average_monthly_expense": round(monthly.mean(), 2),
        "predicted_next_month": round(predicted, 2),
        "growth_rate": round(avg_growth * 100, 2)
    }