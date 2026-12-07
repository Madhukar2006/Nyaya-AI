# NyayaAI — AI Legal Information Assistant

NyayaAI is a Flask application for general legal information about Indian law. It includes account registration and login, private chat history, legal topic pages, document text extraction and Groq-powered analysis, and a responsive web interface.

> NyayaAI provides general legal information only. It is not a substitute for advice from a qualified lawyer.

## Stack

- Python 3.11+
- Flask and SQLite
- Groq API through the official `groq` Python SDK
- Werkzeug password hashing
- PDF, DOCX, TXT, and Markdown text extraction
- Jinja templates, CSS, and vanilla JavaScript

## Run locally on Windows

1. Install Python 3.11 or newer.
2. Open PowerShell in this project folder and create an environment:

   ```powershell
   py -3.11 -m venv .venv
   .venv\Scripts\Activate.ps1
   python -m pip install -r requirements.txt
   Copy-Item .env.example .env
   ```

3. Edit `.env`: set `GROQ_API_KEY` and replace `SECRET_KEY` with a long random value. Keep `.env` private.
4. Start the app with `python app.py`, or double-click `Run.bat`. Open <http://127.0.0.1:5000>.

Generate a local secret with:

```powershell
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

The database defaults to `database/nyayaai.db`. Set `NYAYAAI_DATA_DIR` or `DATABASE_PATH` to move it. Uploads are held temporarily under `uploads/` during extraction and removed after processing; extracted text and document metadata are stored in SQLite.

## Environment variables

| Variable | Required | Purpose |
|---|---:|---|
| `GROQ_API_KEY` | For AI features | Server-side Groq API key |
| `GROQ_MODEL` | No | Model ID; defaults to `openai/gpt-oss-120b` |
| `SECRET_KEY` | Production | Flask session signing key; required when `APP_ENV=production` |
| `APP_ENV` | No | `development` locally; set to `production` when hosted |
| `NYAYAAI_DATA_DIR` | No | Data directory; defaults to the project `database/` folder |
| `DATABASE_PATH` | No | Explicit SQLite file path; takes precedence over the default |
| `UPLOAD_FOLDER` | No | Temporary upload location; defaults to project `uploads/` |
| `PORT` | No | Local port; hosting platforms provide this automatically |

## Deploying

See [DEPLOYMENT.md](DEPLOYMENT.md) for Render setup, environment variables, persistent storage limits, and the exact start command. `wsgi.py` exports the Flask application as `wsgi:app` for Gunicorn.

## Tests

Run the available test suite with:

```powershell
python -m unittest discover -s tests -v
```

## Security notes

- Passwords are stored using Werkzeug's password hashing.
- State-changing routes require a CSRF token.
- Private chat and document queries are scoped to the signed-in user's ID.
- SQL uses bound parameters.
- File requests are limited to 10 MiB; accepted file extensions and basic PDF/DOCX structure are checked before extraction.
- Production mode requires a secret key, disables Flask debug mode, and marks session cookies Secure, HttpOnly, and SameSite=Lax.
- Never commit `.env`, API keys, the database, or user documents.

## Project layout

```text
app.py                  Flask routes and application setup
config.py               Environment-based configuration
wsgi.py                 Production WSGI entry point
render.yaml             Render demo service configuration
requirements.txt        Runtime dependencies
database/db.py          SQLite connection and data access helpers
database/schema.sql     SQLite schema
services/ai_service.py  Groq chat and document analysis
services/legal_prompt.py Legal response instructions
services/document_service.py Upload validation and text extraction
templates/              Jinja pages
static/                  CSS and browser JavaScript
tests/                   Available automated tests
```
