import logging
from langchain_groq import ChatGroq
from config import GROQ_API_KEY, MODEL_NAME

logging.basicConfig(
    filename="app.log",
    level=logging.ERROR,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

llm = ChatGroq(
    api_key=GROQ_API_KEY,
    model=MODEL_NAME
)


def explain_with_llm(context, question):

    prompt = f"""
You are an AI financial assistant focused on expense analysis and financial optimization.

Use the provided context carefully.

Rules:
- Answer clearly
- Keep answers concise
- Use simple financial language
- Do NOT invent financial numbers
- If data is missing, say so
- Focus only on relevant information

Context:
{context}

User Question:
{question}

Answer:
"""

    try:
        response = llm.invoke(prompt)
        return response.content

    except Exception:
        logging.exception("LLM invocation failed")
        return (
            "Something went wrong while generating the AI response. "
            "Please try again later."
        )