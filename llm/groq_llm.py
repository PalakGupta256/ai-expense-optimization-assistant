from langchain_groq import ChatGroq
from config import GROQ_API_KEY, MODEL_NAME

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
        return llm.invoke(prompt).content

    except Exception as e:
        return f"⚠️ LLM Error: {str(e)}"