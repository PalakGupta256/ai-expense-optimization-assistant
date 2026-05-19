import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

def category_pie_chart(df):

    data = df[df["type"] == "expense"]

    if data.empty:
        return px.pie(title="No expense data available")

    data = (
        data.groupby("category")["amount"]
        .sum()
        .reset_index()
        .sort_values("amount", ascending=False)
    )

    fig = px.pie(
        data,
        names="category",
        values="amount",
        hole=0.45,
        title="Spending by Category"
    )

    fig.update_traces(
        textinfo="percent+label",
        hovertemplate=(
            "<b>%{label}</b><br>"
            "Amount: ₹%{value:,.0f}<br>"
            "Share: %{percent}<extra></extra>"
        )
    )

    fig.update_layout(
        height=450,
        margin=dict(t=60, b=20, l=20, r=20)
    )

    return fig

def monthly_trend(df):

    import pandas as pd
    import plotly.graph_objects as go

    expense_df = df[df["type"] == "expense"].copy()

    # Ensure proper datetime
    expense_df["date"] = pd.to_datetime(
        expense_df["date"]
    )

    # Create month period
    expense_df["month_period"] = (
        expense_df["date"]
        .dt.to_period("M")
    )

    # Group correctly by actual month
    monthly_expenses = (
        expense_df
        .groupby("month_period")["amount"]
        .sum()
        .reset_index()
    )

    # Convert back to display format
    monthly_expenses["month"] = (
        monthly_expenses["month_period"]
        .dt.strftime("%b %Y")
    )

    fig = go.Figure()

    fig.add_trace(
        go.Scatter(
            x=monthly_expenses["month"],
            y=monthly_expenses["amount"],
            mode="lines+markers",
            name="Expenses"
        )
    )

    fig.update_layout(
        title="Monthly Expenses",
        xaxis_title="Month",
        yaxis_title="Expenses (₹)",
        template="plotly_white",
        height=450
    )

    return fig

def financial_overview(df):

    import plotly.graph_objects as go
    from tools import analytics

    summary = analytics.full_summary(df)

    metrics = ["Income", "Expenses", "Savings"]

    values = [
        summary["income"],
        summary["expenses"],
        summary["savings"]
    ]

    colors = [
        "#2E8B57",   # green
        "#DC143C",   # red
        "#1E90FF"    # blue
    ]

    fig = go.Figure()

    fig.add_trace(
        go.Bar(
            x=metrics,
            y=values,
            text=[f"₹{v:,.0f}" for v in values],
            textposition="outside",
            marker_color=colors
        )
    )

    fig.update_layout(
        title="Financial Overview",
        xaxis_title="Metrics",
        yaxis_title="Amount (₹)",
        template="plotly_white",
        height=450,
        showlegend=False
    )

    return fig
    
def future_forecast_chart(df, predicted_expense):

    expenses = df[df["type"] == "expense"].copy()

    monthly = (
        expenses
        .groupby(
            expenses["date"].dt.to_period("M")
        )["amount"]
        .sum()
        .reset_index()
    )

    monthly["month"] = (
        monthly["date"]
        .dt.to_timestamp()
    )

    next_month = (
        monthly["month"].max()
        + pd.offsets.MonthBegin(1)
    )

    forecast_df = pd.DataFrame({
        "month": [next_month],
        "amount": [predicted_expense]
    })

    fig = go.Figure()

    fig.add_trace(
        go.Scatter(
            x=monthly["month"],
            y=monthly["amount"],
            mode="lines+markers",
            name="Historical",
            line=dict(width=3)
        )
    )

    fig.add_trace(
        go.Scatter(
            x=[
                monthly["month"].iloc[-1],
                forecast_df["month"].iloc[0]
            ],
            y=[
                monthly["amount"].iloc[-1],
                forecast_df["amount"].iloc[0]
            ],
            mode="lines+markers+text",
            text=["", f"₹{predicted_expense:,.0f}"],
            textposition="top center",
            name="Forecast"
        )
    )

    fig.update_layout(
        title="Monthly Expense Forecast",
        height=420,
        hovermode="x unified",
        xaxis=dict(
            title="Month",
            tickformat="%b %Y"
        ),
        yaxis=dict(
            title="Expenses (₹)",
            tickprefix="₹"
        ),
        margin=dict(t=60, b=20, l=20, r=20)
    )

    return fig