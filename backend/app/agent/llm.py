import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
# NOTE: the assignment brief's specified model, gemma2-9b-it, was decommissioned
# by Groq on Aug 8, 2025 (see https://console.groq.com/docs/deprecations).
# Defaulting to llama-3.3-70b-versatile, which the brief explicitly names as an
# acceptable alternative ("you may also consider llama-3.3-70b-versatile for
# context"). Override via GROQ_MODEL env var if needed.
GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")


def get_llm(temperature: float = 0.2):
    """
    Returns a Groq-backed chat model. See note above on model choice.
    """
    return ChatGroq(
        api_key=GROQ_API_KEY,
        model=GROQ_MODEL,
        temperature=temperature,
    )
