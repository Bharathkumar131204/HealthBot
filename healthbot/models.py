"""Initialize Gemini and the assessment-required community Tavily tool."""
import os
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_community.tools.tavily_search import TavilySearchResults
from .config import load_config

TRUSTED_DOMAINS = [
    "medlineplus.gov", "nih.gov", "cdc.gov", "who.int", "nhs.uk",
    "mayoclinic.org", "clevelandclinic.org", "fda.gov",
]


def create_services():
    model_name = load_config()
    llm = ChatGoogleGenerativeAI(
        model=model_name,
        api_key=os.environ["GOOGLE_API_KEY"],
        vertexai=False,
        timeout=60,
        max_retries=1,
    )
    search = TavilySearchResults(
        max_results=5,
        search_depth="basic",
        include_domains=TRUSTED_DOMAINS,
        include_answer=False,
        include_raw_content=False,
        include_images=False,
    )
    return llm, search
