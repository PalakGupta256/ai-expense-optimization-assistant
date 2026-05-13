def get_category_expense(df, category: str):
    filtered = df[
        (df["type"] == "expense") &
        (df["category"].str.lower() == category.lower())
    ]
    return filtered["amount"].sum()