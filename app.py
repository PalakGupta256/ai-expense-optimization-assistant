MAX_PROMPT_LENGTH = 500
MAX_FILE_SIZE_MB = 5

import streamlit as st

st.set_page_config(
    page_title="AI Expense Optimization Assistant",
    layout="wide"
)

st.markdown("""
<style>
.block-container {
    padding-top: 1.5rem;
    padding-bottom: 1rem;
}
</style>
""", unsafe_allow_html=True)

import logging
from tools.data_loader import load_csv
from tools import analytics
from tools.router import smart_route
from tools.charts import category_pie_chart, monthly_trend, financial_overview, future_forecast_chart
from tools.insights import generate_financial_context
from tools.predictions import future_expense_prediction
from llm.groq_llm import explain_with_llm
from utils.helpers import format_currency

st.title("📊 AI Expense Optimization Assistant")

st.caption(
    "Analyze spending patterns, detect overspending, "
    "and generate personalized financial insights."
)

# ---------------- STATE ----------------
if "chats" not in st.session_state:
    st.session_state.chats = {}

if "active_chat" not in st.session_state:
    st.session_state.active_chat = "Chat 1"

if st.session_state.active_chat not in st.session_state.chats:
    st.session_state.chats[st.session_state.active_chat] = {
        "messages": [],
        "df": None,
        "title": "New Analysis",
        "renamed": False
    }

chat_data = st.session_state.chats[st.session_state.active_chat]

# ---------------- SIDEBAR ----------------
st.sidebar.title("📂 Financial Sessions")

st.sidebar.markdown("## 💬 Try Asking")

st.sidebar.info("""
- Analyze my spending behavior
- Show category wise expenditure
- How can I optimize my spending?
- Detect unusual spending patterns
- Predict my future expenses
""")

if st.sidebar.button("➕ New Analysis"):
    name = f"Chat {len(st.session_state.chats)+1}"
    st.session_state.chats[name] = {
        "messages": [],
        "df": None,
        "title": "New Analysis",
        "renamed": False
    }
    st.session_state.active_chat = name
    st.rerun()

for cid, chat in st.session_state.chats.items():
    if st.sidebar.button(
        ("👉 " if cid == st.session_state.active_chat else "") + chat["title"],
        key=cid
    ):
        st.session_state.active_chat = cid
        st.rerun()

# ---------------- TITLE ----------------
st.subheader(f"📁 {chat_data['title']}")

# ---------------- FILE UPLOAD ----------------
file = st.file_uploader(
    "Upload Transaction CSV",
    type=["csv"],
    help="""
        Required CSV columns:
        - `date`
        - `amount`
        - `category`
        - `type`
        """,
    key=f"file_uploader_{st.session_state.active_chat}"
)

if file:

    try:

        file_size_mb = file.size / (1024 * 1024)

        if file_size_mb > MAX_FILE_SIZE_MB:
            st.error("File too large. Maximum allowed size is 5MB.")
            st.stop()

        chat_data["df"] = load_csv(file)

        st.success(
            "✅ Financial data uploaded and analyzed successfully."
        )

    except Exception:

        logging.exception("CSV upload failed")

        st.error(
            "Invalid or unsupported CSV file."
        )
        
df = chat_data["df"]

# ---------------- FINANCIAL OVERVIEW ----------------

if df is not None:

    summary = analytics.full_summary(df)

    health_score = analytics.financial_health_score(df)

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            "💰 Income",
            f"₹{summary['income']:,.0f}"
        )

    with col2:
        st.metric(
            "💸 Expenses",
            f"₹{summary['expenses']:,.0f}"
        )

    with col3:
        st.metric(
            "📈 Savings Rate",
            f"{summary['savings_rate']:.1f}%"
        )

    with col4:
        st.metric(
            "💳 Financial Health",
            f"{health_score}/100"
        )

    st.divider()

# ---------------- CHAT INPUT ----------------
user_input = st.chat_input("Ask about spending, savings, categories, or financial insights...")

if user_input:

    user_input = user_input.strip()

    if len(user_input) > MAX_PROMPT_LENGTH:
        st.error("Prompt too long. Please keep it under 500 characters.")
        st.stop()

    route = smart_route(user_input)
    response_text = None

    # SAVE USER MESSAGE FIRST (IMPORTANT FIX)
    chat_data["messages"].append(("user", user_input))

    # ---------------- FINANCE ----------------
    if route == "finance":

        if df is None:
            response_text = explain_with_llm(
                """
                You are a helpful AI assistant.
                
                If financial data is available,
                prioritize finance-focused responses.

                Otherwise answer normally.
                """,
                user_input
            )

        else:
            q = user_input.lower()

            # ---------------- FUTURE PREDICTION ----------------
            if (
                "future" in q or
                "predict" in q or
                "forecast" in q or
                "next month" in q or
                "future trend" in q
            ):

                prediction = future_expense_prediction(df)

                next_expense = prediction['predicted_next_month']

                forecast_fig = future_forecast_chart(df, next_expense)

                expense_df = df[df["type"] == "expense"]

                matched_category = None

                categories = expense_df["category"].str.lower().unique()

                for cat in categories:
                    if cat in q:
                        matched_category = cat
                        break

                # ---------------- CATEGORY REDUCTION SIMULATION ----------------
                if matched_category:

                    category_total = expense_df[
                        expense_df["category"].str.lower() == matched_category
                    ]["amount"].sum()

                    reduction = category_total * 0.20

                    reduced_future = next_expense - reduction

                    response_text = f"""
                    Your current spending on {matched_category.title()}
                    is ₹{category_total:,.0f}.

                    If you reduce spending in this category by 20%,
                    your estimated future monthly expense could decrease to
                    approximately ₹{reduced_future:,.0f}.

                    This may improve your overall savings trend.
                    """

                # ---------------- NORMAL FUTURE RESPONSE ----------------
                else:

                    top_category_data = (
                        expense_df.groupby("category")["amount"]
                        .sum()
                        .sort_values(ascending=False)
                    )

                    top_category = top_category_data.index[0]

                    top_category_amount = top_category_data.iloc[0]

                    response_text = f"""
                    Based on your recent spending trends, your estimated
                    next month expense is approximately ₹{next_expense:,.0f}.

                    Your highest spending category is {top_category.title()},
                    with expenses of around ₹{top_category_amount:,.0f}.
                    If spending in this category continues at a similar pace,
                    it may remain a major contributor to your future expenses.

                    Monitoring spending in categories like {top_category.title()}
                    could help you maintain a healthier savings pattern in future months.
                    """

            else:
                category = None

                # ---------------- MONTH COMPARISON ----------------
                months = {
                    "january": "01",
                    "february": "02",
                    "march": "03",
                    "april": "04",
                    "may": "05",
                    "june": "06",
                    "july": "07",
                    "august": "08",
                    "september": "09",
                    "october": "10",
                    "november": "11",
                    "december": "12"
                }

                matched_months = []

                for month_name, month_value in months.items():

                    if month_name in q:
                        matched_months.append(
                            (month_name.title(), month_value)
                        )

                # If user asks month-related queries
                if len(matched_months) >= 1:

                    expense_df = df[
                        df["type"] == "expense"
                    ].copy()

                    expense_df["month_name"] = (
                        expense_df["date"]
                        .dt.month_name()
                        .str.lower()
                    )

                    monthly_totals = []

                    for month_name, month_value in matched_months:

                        month_data = expense_df[
                            expense_df["month_name"] == month_name.lower()
                        ]

                        total = month_data["amount"].sum()

                        monthly_totals.append(
                            (month_name, total, month_data)
                        )

                    # ---------- SINGLE MONTH ----------
                    if len(monthly_totals) == 1:

                        month_name, total, month_data = monthly_totals[0]

                        category_breakdown = (
                            month_data.groupby("category")["amount"]
                            .sum()
                            .sort_values(ascending=False)
                        )

                        top_category = category_breakdown.index[0]
                        top_amount = category_breakdown.iloc[0]

                        avg_transaction = (
                            month_data["amount"].mean()
                        )

                        transaction_count = len(month_data)

                        top_3_categories = (
                            category_breakdown.head(3)
                            .index
                            .str.title()
                            .tolist()
                        )

                        response_text = f"""
                        Your total spending in {month_name} was ₹{total:,.0f}.

                        You spent the most on {top_category.title()} at ₹{top_amount:,.0f}, followed by {", ".join(top_3_categories[1:])}.

                        You made {transaction_count} expense transactions during the month, with an average transaction value of approximately ₹{avg_transaction:,.0f}.
                        """

                    # ---------- MULTIPLE MONTHS ----------
                    else:

                        response_text = "Monthly spending comparison:\n\n"

                        highest_month = max(
                            monthly_totals,
                            key=lambda x: x[1]
                        )

                        lowest_month = min(
                            monthly_totals,
                            key=lambda x: x[1]
                        )

                        response_text = ""

                        for month_name, total, month_data in monthly_totals:

                            top_category = (
                                month_data.groupby("category")["amount"]
                                .sum()
                                .sort_values(ascending=False)
                                .index[0]
                            )

                            response_text += (
                                f"In {month_name}, your total spending was ₹{total:,.0f}, "
                                f"with {top_category.title()} being the highest spending category.\n\n"
                            )

                        response_text += (
                            f"Overall, you spent more in {highest_month[0]} "
                            f"and comparatively less in {lowest_month[0]}."
                        )

                else:
                    categories = df["category"].str.lower().unique()

                    for cat in categories:
                        if cat in q:
                            category = cat
                            break

                    if category:
                        data = df[
                            (df["type"] == "expense") &
                            (df["category"].str.lower() == category)
                        ]
                        value = data["amount"].sum()
                        context = f"You spent {format_currency(value)} on {category.title()}"
                    else:
                        summary = analytics.full_summary(df)

                        detailed_context = generate_financial_context(df)

                        context = f"""
                        You are an AI Expense Optimization Assistant.

                        Analyze spending behavior from uploaded transaction data.

                        Use ONLY the user's financial data.

                        {detailed_context}

                        Overall Financial Metrics:
                        - Total Income: ₹{summary['income']:.2f}
                        - Total Expenses: ₹{summary['expenses']:.2f}
                        - Net Savings: ₹{summary['savings']:.2f}
                        - Savings Rate: {summary['savings_rate']:.2f}%
                        - Financial Health Score: {health_score}/100

                        Financial Health Score Formula:
                        - The exact scoring logic is already provided below.
                        - Do not say the formula is unknown or proprietary.
                        - Based primarily on savings rate
                        - Higher savings and lower expenses improve the score
                        - Score is rule-based, not AI-generated
                        - No debt or credit score data is used
                        
                        Rules:
                        - Give personalized insights
                        - Mention categories from uploaded data
                        - Detect overspending patterns
                        - Suggest realistic optimizations
                        - NEVER give generic financial advice
                        - Keep responses concise and under 120 words
                        - Explain calculations in simple human-readable terms
                        - If the requested financial data does not exist in the uploaded transactions, clearly state that the information is unavailable.
                        - Never assume loans, EMIs, investments, or subscriptions unless explicitly present in the data.
                        - Give practical spending optimization suggestions only
                        - Never calculate your own financial health score
                        - Use ONLY the provided Financial Health Score
                        - Never mention debt-to-income ratio, credit score, or credit utilization unless present in uploaded data                
                        """

                    with st.spinner("Analyzing your finances..."):
                        response_text = explain_with_llm(context, user_input)

                        for cat in df["category"].unique():
                            response_text = response_text.replace(cat, cat.title())
                            response_text = response_text.replace(cat.lower(), cat.title())

    # ---------------- CHART ----------------
    elif route == "chart":

        if df is None:
            chat_data["messages"].append(("assistant", "📂 Upload CSV for charts"))

        else:
            q = user_input.lower()

            if "monthly" in q:
                fig = monthly_trend(df)
                text = "📈 Monthly income vs expense trend analysis"

            elif ("category wise" in q or "category-wise" in q or "breakdown" in q):
                fig = category_pie_chart(df)
                text = "📊 Expense distribution across spending categories"

            else:
                fig = financial_overview(df)
                text = "💰 Financial overview generated from uploaded transactions"

            chat_data["messages"].append(("assistant", text))
            chat_data["messages"].append(("chart", fig))

    # ---------------- GENERAL ----------------
    else:

        if df is None:
            response_text = explain_with_llm(
                """
                You are a friendly AI assistant.

                If the user asks casual or general questions,
                respond normally and conversationally.

                If the user asks finance-related questions,
                ask them to upload a CSV file first.
                """,
                user_input
            )

        else:

            summary = analytics.full_summary(df)

            detailed_context = generate_financial_context(df)

            context = f"""
            You are an AI Expense Optimization Assistant.

            Your ONLY purpose is:
            - financial analysis
            - expense optimization
            - spending behavior insights

            User Financial Data:
            {detailed_context}

            Overall Metrics:
            - Total Income: ₹{summary['income']:.2f}
            - Total Expenses: ₹{summary['expenses']:.2f}
            - Net Savings: ₹{summary['savings']:.2f}
            - Savings Rate: {summary['savings_rate']:.2f}%

            IMPORTANT:
            - Always answer using uploaded financial data
            - Never behave like a generic chatbot
            - Keep responses financial-focused
            """

            with st.spinner("Analyzing your finances..."):
                response_text = explain_with_llm(context, user_input)

                for cat in df["category"].unique():
                    response_text = response_text.replace(cat, cat.title())
                    response_text = response_text.replace(cat.lower(), cat.title())
                
    # SAVE ASSISTANT RESPONSE
    if response_text:
        chat_data["messages"].append(("assistant", response_text))

        if (
            route == "finance"
            and df is not None
            and (
                "future" in user_input.lower() or
                "predict" in user_input.lower() or
                "forecast" in user_input.lower() or
                "next month" in user_input.lower() or
                "future trend" in user_input.lower()
            )
        ):
            chat_data["messages"].append(("chart", forecast_fig))

    # ---------------- AUTO CHAT RENAMING ----------------
    if not chat_data["renamed"]:

        prompt = f"""
Create a very short chat title (2–4 words max).
No explanation.

User message:
{user_input}

Return only title.
"""

        title = explain_with_llm("You generate chat titles", prompt)

        if not title:
            title = "Finance Chat"

        title = " ".join(title.strip().replace('"', '').split()[:4])

        chat_data["title"] = title
        chat_data["renamed"] = True

# ---------------- DISPLAY ----------------
for item in chat_data["messages"]:

    if isinstance(item, tuple) and item[0] == "chart":
        st.plotly_chart(item[1], width="stretch", key=str(id(item)))

    else:
        role, msg = item
        with st.chat_message(role):
            st.write(msg)