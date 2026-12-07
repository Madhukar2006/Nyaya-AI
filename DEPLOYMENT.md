# NyayaAI deployment guide

## Render demo deployment

The included `render.yaml` creates a **free, ephemeral demo service**. It is suitable for a short classroom demonstration with test accounts and test documents. Render's free web services have an ephemeral filesystem: the SQLite database, accounts, conversations, and extracted document data can disappear after a restart or deploy. Free services can also spin down when idle. Do not use this setup for real legal matters or data that must be retained.

### Deploy from GitHub

1. Commit and push the project to a GitHub repository that Render can access. Do not include `.env`, `database/nyayaai.db`, uploaded files, or virtual environments. The local `.env` is preserved on this computer but excluded from the Git index; if any real credential was committed earlier, rotate it before making the repository public.
2. In Render, choose **New → Blueprint**, connect the repository, and let Render read `render.yaml`.
3. In the created service's **Environment** settings, set `GROQ_API_KEY` to a key created in the Groq console. Keep the key in Render's secret environment setting; do not put it in source control.
4. Confirm that `SECRET_KEY` has a generated random value, `APP_ENV` is `production`, and the start command is `gunicorn wsgi:app --bind 0.0.0.0:$PORT --workers 1 --threads 4 --timeout 120`.
5. Deploy. Wait for the build and health check, open the `onrender.com` URL, create a demo account, and exercise chat and uploads.

The blueprint intentionally uses one worker because the app uses SQLite. Do not scale it to multiple instances or workers with local SQLite storage.

### Persistent data option

Render Free web services do **not** support persistent disks. A paid Render web service can attach a persistent disk. To keep this app's SQLite data across restarts on Render, use a paid single-instance service, attach a disk mounted at `/var/data`, and set:

```text
NYAYAAI_DATA_DIR=/var/data
DATABASE_PATH=/var/data/nyayaai.db
UPLOAD_FOLDER=/var/data/uploads
```

Keep one app instance for SQLite. A disk is not shared across horizontally scaled instances and can limit zero-downtime deploy behavior. The app currently deletes uploaded binaries after extraction; the data that needs persistence is the SQLite database, including extracted document text.

For a longer-lived multi-instance deployment, migrate SQLite to a managed PostgreSQL database and use durable object storage only if uploaded binaries should be retained. That migration is not included here.

## Other hosting providers

Any Python host that runs Gunicorn and supports environment variables can serve this app with `gunicorn wsgi:app --bind 0.0.0.0:$PORT --workers 1 --threads 4 --timeout 120`. Check that provider's filesystem rules before relying on SQLite or local files. On ephemeral platforms, data is lost on restart/redeploy; use a persistent disk or migrate to managed PostgreSQL for durable records.

## Required environment values

```text
APP_ENV=production
SECRET_KEY=<long random secret>
GROQ_API_KEY=<Groq API key>
GROQ_MODEL=openai/gpt-oss-120b
DATABASE_PATH=<persistent path if records must survive>
UPLOAD_FOLDER=<writable temporary or persistent path>
```

The app refuses to start in production without `SECRET_KEY`. If `GROQ_API_KEY` is missing, the web app can start but AI chat and document analysis return a configuration error.

## Local Windows production-server smoke check

Gunicorn does not run natively on Windows and is excluded from Windows dependency installation. Use `python app.py` for local development. For a local WSGI import check, use `python -c "from wsgi import app; print(app.name)"`. For a production server on Windows, use a compatible WSGI server such as Waitress only if it is added and pinned separately; Render uses Gunicorn on Linux.

## Provider references

- [Render Flask deployment](https://render.com/docs/deploy-flask)
- [Render free service limitations](https://render.com/docs/free)
- [Render persistent disks](https://render.com/docs/disks)
- [Groq Python quickstart](https://console.groq.com/docs/quickstart)
- [Groq supported models](https://console.groq.com/docs/models)
- [Groq model deprecations](https://console.groq.com/docs/deprecations)
