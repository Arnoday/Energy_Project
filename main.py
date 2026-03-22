import os
import sys
from datetime import datetime
from dotenv import load_dotenv
from agent import run_research_query

load_dotenv()

def persist_to_knowledge_base(query: str, summary: str) -> None:
    """Append research summary to knowledge_base.txt"""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    entry = f"\n\n---\nTimestamp: {timestamp}\nQuery: {query}\n\n{summary}\n---\n"

    try:
        with open("knowledge_base.txt", "a", encoding="utf-8") as f:
            f.write(entry)
        print("✅ Summary persisted to knowledge_base.txt")
    except IOError as e:
        print(f"❌ Error writing to knowledge_base: {e}")

def main():
    if len(sys.argv) != 2:
        print("Usage: python main.py \"your energy research query\"")
        print("Example: python main.py \"latest advancements in solar energy\"")
        sys.exit(1)

    query = sys.argv[1]
    print(f"🔍 Researching: {query}")
    print("=" * 60)

    # Validate API key
    if not os.getenv("GROQ_API_KEY"):
        print("❌ Error: Set GROQ_API_KEY in .env file.")
        print("Get your key at: https://console.groq.com/")
        sys.exit(1)

    try:
        # Run research pipeline
        print("\n📡 Initializing CrewAI agents...\n")
        result = run_research_query(query)

        print("\n" + "=" * 60)
        print("📄 RESEARCH SUMMARY:")
        print("=" * 60)
        print(result)
        print("=" * 60)

        # Persist to knowledge base
        persist_to_knowledge_base(query, result)

    except Exception as e:
        print(f"❌ Error during research: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()

