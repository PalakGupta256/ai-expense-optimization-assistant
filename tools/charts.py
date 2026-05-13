import plotly.express as px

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
    df = df.copy()

    if "date" not in df.columns:
        return px.line(title="Invalid date column")

    df["date"] = df["date"].dt.to_period("M").astype(str)

    data = df.groupby(["date", "type"])["amount"].sum().reset_index()

    return px.line(
        data,
        x="date",
        y="amount",
        color="type",
        title="Monthly Trend"
    )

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