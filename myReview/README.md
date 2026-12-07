# myReview portfolio

## Run locally

Install dependencies, then run migrations and start Django:

```powershell
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Create an admin account with `python manage.py createsuperuser`. Use `/admin/` to manage portfolio projects and contact messages.

## OpenAI chat assistant

The chat widget calls OpenAI from Django; the API key is never sent to the browser. Set `OPENAI_API_KEY` in the environment before starting the server. Optionally set `OPENAI_MODEL` (defaults to `gpt-4o-mini`).

For PowerShell:

```powershell
$env:OPENAI_API_KEY = "your-api-key"
python manage.py runserver
```

Chat messages are sent to OpenAI for responses and are not stored by this application. The chat endpoint has a basic per-IP request limit.
