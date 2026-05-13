def smart_route(query: str):

    q = query.lower()

    chart_keywords = [
        "chart",
        "graph",
        "plot",
        "visualize",
        "visualization",
        "pie",
        "bar",
        "line",
        "breakdown",
        "distribution",
        "category wise",
        "category-wise",
        "overview",
        "show"
    ]

    finance_keywords = [
        "summary",
        "financial",
        "income",
        "expense",
        "expenses",
        "save",
        "saving",
        "savings",
        "spent",
        "spend",
        "money",
        "cash",
        "budget",
        "rate",
        "expenditure",
        "optimize",
        "cut back",
        "improve",
        "reduce",
        "overspending",
        "advice",
        "recommendation",
        "insights",
        "patterns",
        "analysis",
        "financial health",
        "score",
        "transaction",
        "transactions",
        "analyze",
        "analytics",
        "health",
        "salary",
        "subscription",
        "food",
        "shopping",
        "groceries"
    ]

    if any(word in q for word in chart_keywords):
        return "chart"

    if any(word in q for word in finance_keywords):
        return "finance"

    return "general"