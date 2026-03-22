import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq

load_dotenv()

DEFAULT_GROQ_MODEL = "llama-3.1-8b-instant"

def perform_duckduckgo_search(query: str, max_results: int = 5) -> list[dict]:
    if not query or not isinstance(query, str):
        raise ValueError("query must be a non-empty string")

    from ddgs import DDGS
    with DDGS() as ddgs:
        results = ddgs.text(query, max_results=max_results)

    return results or []

def format_search_results(results: list[dict]) -> str:
    pieces = []
    for i, r in enumerate(results, start=1):
        title = (r.get("title") or "").strip() or "(no title)"
        link = r.get("href") or r.get("link") or r.get("url") or "(no link)"
        snippet = (r.get("body") or r.get("snippet") or "").strip()
        pieces.append(f"{i}. {title}\n{link}\n{snippet}")
    return "\n\n".join(pieces)

def run_research_query(query: str) -> str:
    """Execute research query using LangChain's ChatGroq for summarization"""
    if not query or not isinstance(query, str):
        raise ValueError("query must be a non-empty string")

    # Perform search
    results = perform_duckduckgo_search(query, max_results=5)
    search_results_text = format_search_results(results) or "No search results found."

    # Use LangChain's ChatGroq for summarization
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise ValueError("GROQ_API_KEY is required in .env")

    llm = ChatGroq(
        model=DEFAULT_GROQ_MODEL,
        temperature=0.1,
        api_key=api_key
    )

    prompt = f"""
    You are an expert energy sector researcher.

    Task: Analyze and summarize the query "{query}" from the following search results.

    Search results:
    {search_results_text}

    Produce a response with these sections:
    1) Introduction
    2) Key findings (bullet list)
    3) Top sources (3-5)
    4) Conclusion
    Be factual, concise, and cite sources where possible.
    """

    messages = [
        {"role": "system", "content": "You are a helpful assistant that summarizes energy research content."},
        {"role": "user", "content": prompt},
    ]

    response = llm.invoke(messages)
    return response.content

