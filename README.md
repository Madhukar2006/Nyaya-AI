# NyayaAI ⚖️
### AI-Powered Legal Information Assistant for Indian Law

NyayaAI is an educational web application that helps people explore general information about Indian law through an AI-powered chat assistant and document analysis tools. Built with **Python, Flask, SQLite, and the Groq API**, it provides a simple interface for asking legal-information questions, understanding legal documents, and exploring common legal topics.

> [!IMPORTANT]
> **Educational use only.** NyayaAI provides general legal information, not legal advice. AI-generated content can be incomplete, outdated, or inaccurate. It does not create an advocate-client relationship and must not be relied on as a substitute for advice from a qualified legal professional.

---

## ✨ Features

- **AI legal information chat** — ask general questions about Indian law using the configured Groq model.
- **Multilingual interaction** — communicate in English, Hindi, and Hinglish.
- **Private conversation history** — authenticated users can access their own saved conversations.
- **Legal document analysis** — upload supported documents and request AI-assisted explanations.
- **Multiple analysis modes** — full analysis, summary, simple-language explanation, key points, important dates, and legal terms.
- **Legal library** — browse introductory information about common legal topics.
- **Account management** — registration, login, logout, and profile management.
- **Responsive interface** — web pages built with HTML, CSS, Jinja templates, and vanilla JavaScript.
- **Environment-based configuration** — keep API credentials and deployment settings outside the source code.

## 🧰 Technology Stack

| Layer | Technology |
|---|---|
| Backend | Python 3.11+, Flask |
| AI integration | Groq API, official `groq` Python SDK |
| Default AI model | `openai/gpt-oss-120b` |
| Database | SQLite |
| Authentication | Flask sessions, Werkzeug password hashing |
| Templates | Jinja |
| Frontend | HTML5, CSS3, vanilla JavaScript |
| PDF extraction | pypdf |
| Word document extraction | python-docx |
| Configuration | python-dotenv |
| Production server | Gunicorn (Linux hosting) |

## 🏗️ Application Overview

1. A user registers or signs in.
2. Flask manages the authenticated session and protects private routes.
3. Legal questions are passed to the AI service, which builds the legal-information prompt and sends the request to the configured Groq model.
4. Conversations and messages are stored in SQLite and retrieved within the signed-in user's account scope.
5. For document analysis, the document service validates the upload and extracts readable text.
6. The AI service processes the extracted text using the selected analysis mode.
7. The temporary uploaded file is removed after processing. Extracted document text and metadata are stored in the application's database.

## 📁 Project Structure

```text
Nyaya-AI/
├── app.py                       # Flask application, routes and session handling
├── config.py                    # Environment-based application configuration
├── wsgi.py                      # Production WSGI entry point
├── render.yaml                  # Render Blueprint configuration
├── requirements.txt             # Python dependencies
├── .env.example                 # Environment variable template
├── .gitignore
├── LICENSE
├── DEPLOYMENT.md                # Hosting and deployment guide
│
├── database/
│   ├── db.py                    # SQLite database operations
│   └── schema.sql               # Database schema
│
├── services/
│   ├── ai_service.py            # Groq chat and document analysis
│   ├── legal_prompt.py          # Legal assistant prompt construction
│   └── document_service.py      # Upload validation and text extraction
│
├── templates/                   # Jinja HTML templates
├── static/
│   ├── css/                     # Application styles
│   └── js/                      # Browser-side JavaScript
│
├── tests/                       # Automated tests
└── uploads/                     # Temporary upload directory (created as needed)
```

## 🚀 Getting Started

### Prerequisites

- Python **3.11 or newer**
- A [Groq API key](https://console.groq.com/keys) for AI chat and document analysis
- Git

### 1. Clone the repository

```bash
git clone https://github.com/Madhukar2006/Nyaya-AI.git
cd Nyaya-AI
```

### 2. Create and activate a virtual environment

**Windows (PowerShell):**

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, use Command Prompt:

```bat
.venv\Scripts\activate.bat
```

**macOS / Linux:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### 4. Configure environment variables

Copy the example file.

**Windows (PowerShell):**
```powershell
Copy-Item .env.example .env
```

**macOS / Linux:**
```bash
cp .env.example .env
```

Open `.env` and configure the values:

```dotenv
APP_ENV=development
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=openai/gpt-oss-120b
SECRET_KEY=your_random_flask_secret_key
```

Generate a secure Flask secret key locally:

```bash
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

Use a Groq model ID available to your account. The application defaults to `openai/gpt-oss-120b` when `GROQ_MODEL` is not set.

> [!CAUTION]
> Never commit your `.env` file, API keys, production secret keys, database files, or private user documents. Always verify what is staged before pushing.

### 5. Run the application

```bash
python app.py
```

Open **http://127.0.0.1:5000** in your browser.

The application initializes its SQLite database when it starts. AI features require a valid `GROQ_API_KEY`; the web application can start without it, but chat and document analysis will not be available.

## ⚙️ Configuration

NyayaAI reads configuration from environment variables, with local values loaded from `.env`.

| Variable | Required | Description |
|---|---|---|
| `GROQ_API_KEY` | For AI features | Server-side Groq API key |
| `GROQ_MODEL` | No | Groq model ID; defaults to `openai/gpt-oss-120b` |
| `SECRET_KEY` | Production | Flask session signing key; required when `APP_ENV=production` |
| `APP_ENV` | No | Application environment; defaults to `development` |
| `NYAYAAI_DATA_DIR` | No | Database data directory; defaults to the project's `database/` directory |
| `DATABASE_PATH` | No | Explicit SQLite database path; takes precedence over the default database path |
| `UPLOAD_FOLDER` | No | Temporary upload directory; defaults to the project's `uploads/` directory |
| `PORT` | Hosting | Port supplied by the hosting platform |

For production, set `APP_ENV=production` and provide a strong, unique `SECRET_KEY`. Production mode disables Flask debug mode and enables secure session-cookie settings.

## 📄 Supported Documents

| Format | Processing |
|---|---|
| PDF | Extracts selectable text using pypdf |
| DOCX | Extracts document paragraph text using python-docx |
| TXT | Reads UTF-8 text |
| MD | Reads Markdown text |

### Document analysis modes

- **Full analysis:** summary, important points, possible concerns, and questions to ask a lawyer.
- **Summarize:** a short overview of the document.
- **Simple explanation:** explains the document in plain language.
- **Key points:** highlights important rights, obligations, and conditions.
- **Dates:** identifies dates, deadlines, and time periods.
- **Legal terms:** explains technical legal terminology.

### Current limitations

- Maximum upload size is **10 MiB**.
- PDF extraction supports selectable text, not OCR. Scanned/image-only PDFs may return no readable text.
- PDF processing is limited to 250 pages.
- The AI document-analysis prompt currently uses up to 8,000 characters of extracted text.
- Extracted text is capped during document extraction; complex layouts, tables, images, and formatting may not be represented accurately.
- AI analysis is informational and should be checked against the original document and reliable legal sources.

## 🧪 Running Tests

Run the automated test suite from the project root with the virtual environment activated:

```bash
python -m unittest discover -s tests -v
```

## ☁️ Deployment

NyayaAI includes a Render Blueprint in `render.yaml` and a production WSGI entry point in `wsgi.py`.

For the full deployment walkthrough, environment setup, start command, and storage guidance, see **[DEPLOYMENT.md](DEPLOYMENT.md)**.

The production start command used by the deployment configuration is:

```bash
gunicorn wsgi:app --bind 0.0.0.0:$PORT --workers 1 --threads 4 --timeout 120
```

> [!WARNING]
> The included Render configuration is a **free, ephemeral demo setup**. Its local SQLite database and user data can be lost after a restart or redeployment. Do not use ephemeral storage for important or real legal records. Review [DEPLOYMENT.md](DEPLOYMENT.md) before deploying, and use suitable persistent storage for any data that must be retained.

## 🔐 Security & Privacy

The project includes several application-level safeguards:

- Passwords are hashed using Werkzeug.
- State-changing requests are protected with a session-based CSRF token.
- Private conversation and document queries are scoped to the authenticated user's ID.
- SQL queries use bound parameters.
- Uploaded filenames are sanitized, and basic PDF/DOCX file-content checks are performed.
- Upload size is limited to 10 MiB.
- Temporary uploaded files are cleaned up after processing.
- API credentials and deployment configuration are read from environment variables.
- Production mode requires a secret key, disables debug mode, and configures session cookies with `Secure`, `HttpOnly`, and `SameSite=Lax`.

These safeguards do not guarantee that the application is suitable for handling confidential or sensitive legal material. Review the code, hosting provider, access controls, backups, and applicable privacy requirements before using real user data.

## ⚖️ Legal Disclaimer

NyayaAI is an educational and informational software project. It is designed to make general legal information easier to explore and understand.

- It is **not a law firm, legal service, or substitute for a qualified advocate**.
- AI-generated responses may be incorrect, incomplete, or out of date.
- The application does not guarantee the accuracy or applicability of any answer to a particular situation.
- Do not rely on NyayaAI alone for legal decisions, deadlines, filings, or court proceedings.
- Verify important information using authoritative and current sources, and consult a qualified legal professional for advice about your circumstances.

## 🛣️ Roadmap

Ideas for future development include:

- OCR support for scanned PDFs and image-based documents.
- Support for additional document formats.
- Voice input for legal questions.
- More regional Indian languages.
- Links and integrations with official Indian legal and government resources.
- Conversation export.
- Case tracking and reminders.

These are planned improvements and are not necessarily available in the current version.

## 📜 License

This project is licensed under the **MIT License**. See the [LICENSE](LICENSE) file for details.

## 👨‍💻 Author

**Madhukar Pal**

- GitHub: [@Madhukar2006](https://github.com/Madhukar2006)
- Repository: [Madhukar2006/Nyaya-AI](https://github.com/Madhukar2006/Nyaya-AI)

---

<p align="center">
  Built with ❤️ to make general legal information easier to explore.
</p>

## Health check

`GET /health` returns `{"status": "ok"}` without loading templates or the database. Deployment platforms can use it as the health-check path (Render is already configured to do so in `render.yaml`).
