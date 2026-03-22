# Autonomous Energy Researcher Agent

## Overview
LLM-powered agent using LangChain and Groq for autonomous energy research. Searches web, synthesizes info, persists summaries.

## Setup
1. `cd energy_researcher_agent`
python -m venv venv
venv\\Scripts\\activate
pip install -r requirements.txt --upgrade
3. Copy `.env.example` to `.env` and add your `GROQ_API_KEY` (get from https://console.groq.com/keys)
4. Run: `python main.py "your energy research query"`

## Example
```
python main.py "What are the latest advancements in renewable energy?"
```

## Files
- `agent.py`: LangChain integration with Groq LLM and DuckDuckGo search
- `main.py`: CLI runner
- `knowledge_base.txt`: Persisted research summaries

Built with Python, LangChain, DuckDuckGo search, Groq LLM.

