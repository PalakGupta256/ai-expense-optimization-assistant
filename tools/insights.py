def generate_financial_context(df):

    expenses = df[df["type"] == "expense"]

    category_data = (
        expenses.groupby("category")["amount"]
        .sum()
        .sort_values(ascending=False)
    )

    total_expense = expenses["amount"].sum()

    top_categories = []

    for category, amount in category_data.items():

        percentage = (
            (amount / total_expense) * 100
            if total_expense > 0 else 0
        )

        top_categories.append(
            f"{category}: ₹{amount:.2f} ({percentage:.1f}%)"
        )

    return f"""
Financial Summary:

Top Expense Categories:
{chr(10).join(top_categories)}

Total Expense: ₹{total_expense:.2f}

Use this data to provide personalized insights.
Avoid generic advice.
"""