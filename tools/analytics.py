def total_income(df):
    return df[df["type"] == "income"]["amount"].sum()

def total_expenses(df):
    return df[df["type"] == "expense"]["amount"].sum()

def net_savings(df):
    return total_income(df) - total_expenses(df)

def savings_rate(df):
    income = total_income(df)
    if income == 0:
        return 0
    rate = (net_savings(df) / income) * 100
    return round(rate, 2)

def full_summary(df):
    return {
        "income": total_income(df),
        "expenses": total_expenses(df),
        "savings": net_savings(df),
        "savings_rate": savings_rate(df)
    }

def financial_health_score(df):

    income = total_income(df)
    expenses = total_expenses(df)

    if income == 0:
        return 0

    savings_ratio = (income - expenses) / income

    score = 50

    if savings_ratio > 0.4:
        score += 30
    elif savings_ratio > 0.2:
        score += 20
    elif savings_ratio > 0.1:
        score += 10

    expense_categories = (
        df[df["type"] == "expense"]["category"]
        .nunique()
    )

    if expense_categories > 5:
        score -= 5

    return min(max(score, 0), 100)