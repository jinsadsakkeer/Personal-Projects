# IT Helpdesk Assistant
Demo portfolio project. Upload PDF or TXT guides and ask questions; answers show their source. If nothing matches, a ticket is created and routed (network, account, hardware, software).

Stack: Python, FastAPI, scikit-learn, SQLite, optional OpenAI API.

## Run
    pip install -r requirements.txt
    uvicorn app:app --reload
Open http://127.0.0.1:8000 (API docs at /docs). Without `OPENAI_API_KEY` it shows the best passage.

## Test
    pytest

## Limits
Keyword-based (TF-IDF) retrieval, a very small training set and no login.
