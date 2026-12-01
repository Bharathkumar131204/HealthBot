"""Test Gemini alone before running the full HealthBot workflow."""
import os
from pathlib import Path
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv(Path(__file__).resolve().parent / "config.env")
llm = ChatGoogleGenerativeAI(
    model=os.getenv("GEMINI_MODEL", "gemini-2.5-flash"),
    api_key=os.environ["GOOGLE_API_KEY"],
    vertexai=False,
    max_retries=0,
)
reply = llm.invoke("Reply with the single word OK.")
print("Gemini API: SUCCESS")
print(reply.content)
