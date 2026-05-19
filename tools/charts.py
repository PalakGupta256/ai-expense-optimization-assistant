import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

def category_pie_chart(df):
    data = df[df["type"] == "expense"]

    if data.empty:
        return px.pie(title="No expense data available")

    data = data.groupby("category")["amount"].sum().reset_index()

    return px.pie(
        data,
        names="category",
        values="amount",
        title="Spending by Category"
    )


def monthly_trend(df):

    expense_df = df[df["type"] == "expense"].copy()

    if expense_df.empty:
        return px.line(title="No expense data available")

    expense_df["month"] = (
        expense_df["date"]
        .dt.to_period("M")
        .dt.to_timestamp()
    )

    data = (
        expense_df
        .groupby("month")["amount"]
        .sum()
        .reset_index()
        .sort_values("month")
    )

    data["label"] = data["month"].dt.strftime("%b %Y")

    fig = px.line(
        data,
        x="label",
        y="amount",
        markers=True,
        title="Monthly Expenses"
    )

    fig.update_traces(
        text=data["amount"],
        texttemplate="₹%{text:,.0f}",
        textposition="top center"
    )

    fig.update_layout(
        xaxis_title="Month",
        yaxis_title="Expenses (₹)",
        height=450,
        showlegend=False
    )

    return fig

def financial_overview(df):
    income = float(df[df["type"] == "income"]["amount"].sum())
    expense = float(df[df["type"] == "expense"]["amount"].sum())
    savings = income - expense

    return px.bar(
        x=["Income", "Expenses", "Savings"],
        y=[income, expense, savings],
        text=[f"₹{income}", f"₹{expense}", f"₹{savings}"],
        title="Financial Overview"
    )

def future_forecast_chart(df, predicted_expense):

    expenses = df[df["type"] == "expense"].copy()

    monthly = (
        expenses
        .groupby(expenses["date"].dt.to_period("M"))["amount"]
        .sum()
        .sort_index()
    )

    # Convert months to readable format
    history_months = [
        period.strftime("%b %Y")
        for period in monthly.index.to_timestamp()
    ]

    history_values = monthly.values.tolist()

    # Next forecast month
    next_month = (
        (monthly.index[-1] + 1)
        .to_timestamp()
        .strftime("%b %Y")
    )

    fig = go.Figure()

    # Historical expense trend
    fig.add_trace(
        go.Scatter(
            x=history_months,
            y=history_values,
            mode="lines+markers",
            name="Historical Expenses"
        )
    )

    # Forecast extension
    fig.add_trace(
        go.Scatter(
            x=[history_months[-1], next_month],
            y=[history_values[-1], predicted_expense],
            mode="lines+markers+text",
            text=["", f"Predicted ₹{predicted_expense:,.0f}"],
            textposition="top center",
            name="Forecast"
        )
    )

    fig.update_layout(
        title="Monthly Expense Forecast",
        xaxis_title="Month",
        yaxis_title="Expenses (₹)",
        height=400
    )

    return fig