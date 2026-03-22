import os
from flask import Flask, render_template, request, redirect, url_for, flash
from dotenv import load_dotenv

load_dotenv()

from agent import run_research_query
from main import persist_to_knowledge_base

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET", "dev-secret")


@app.route("/", methods=["GET"])
def index():
    return render_template("index.html")


@app.route("/search", methods=["POST"])
def search():
    query = request.form.get("query", "").strip()
    if not query:
        flash("Please enter a query.", "warning")
        return redirect(url_for("index"))

    try:
        result = run_research_query(query)
        try:
            persist_to_knowledge_base(query, result)
        except Exception:
            pass
        return render_template("result.html", query=query, result=result)
    except Exception as e:
        flash(f"Error during research: {e}", "danger")
        return redirect(url_for("index"))


def read_history(limit: int | None = None) -> list[dict]:
    """Parse `knowledge_base.txt` and return list of entries.

    Each entry is a dict: {"timestamp": str, "query": str, "summary": str}
    """
    kb = os.path.join(os.getcwd(), "knowledge_base.txt")
    if not os.path.exists(kb):
        return []

    try:
        raw = open(kb, "r", encoding="utf-8").read()
    except Exception:
        return []

    # Entries were appended with separators '---' around them
    parts = [p.strip() for p in raw.split("---") if p.strip()]
    entries: list[dict] = []
    for part in reversed(parts):
        # Expect lines: Timestamp: ...\nQuery: ...\n\n<summary>
        lines = part.splitlines()
        timestamp = ""
        query = ""
        # find timestamp and query
        for i, ln in enumerate(lines[:6]):
            if ln.startswith("Timestamp:"):
                timestamp = ln.replace("Timestamp:", "").strip()
            if ln.startswith("Query:"):
                query = ln.replace("Query:", "").strip()

        # summary is remainder after an empty line following Query
        try:
            # find first blank line index
            blank_idx = next(i for i, ln in enumerate(lines) if ln.strip() == "")
            summary = "\n".join(lines[blank_idx+1:]).strip()
        except StopIteration:
            summary = "\n".join(lines[2:]).strip()

        entries.append({"timestamp": timestamp, "query": query, "summary": summary})
        if limit and len(entries) >= limit:
            break

    return entries


@app.route("/history", methods=["GET"])
def history():
    entries = read_history(limit=200)
    return render_template("history.html", entries=entries)


if __name__ == "__main__":
    port = int(os.getenv("PORT", 5000))
    app.run(debug=True, port=port)
