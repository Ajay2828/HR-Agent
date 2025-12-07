# Ollama HR Agent (Flask + PostgreSQL + Ollama)

Simple project (Option A) — Flask API with a built-in background verification worker (Option 2).
No Docker — use Gunicorn in production.

## Quickstart

1. Copy `.env.example` to `.env` and update values (DATABASE_URL, OLLAMA_URL).
2. Create a Python virtualenv and activate it:
   ```
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```
3. Ensure PostgreSQL is running and accessible by `DATABASE_URL`. Create the database if needed.
4. Start the app (development):
   ```
   export FLASK_APP=app.py
   flask run --host=0.0.0.0 --port=8000
   ```
5. Production with Gunicorn:
   ```
   gunicorn -w 4 -b 0.0.0.0:8000 app:app
   ```

6. ollama pull phi3 (pulling is enough don't need to run)

<!-- ollama run llama3:8b (for reference) -->

## Endpoints

- `POST /upload_resume` form upload `file` (PDF) → returns `candidate_id`
- `POST /upload_job` form upload `file` (PDF) and optional `title` → returns `job_id`
- `POST /match/<candidate_id>/<job_id>` → runs LLM matching and stores the match

Files are stored temporarily under `/tmp` during processing.

Security note: This is a starter template. Encrypt sensitive PII at rest, add authentication, and harden the worker for production.
