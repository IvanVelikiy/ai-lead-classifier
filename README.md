# AI Lead Classifier

Automation that scores incoming leads with an LLM, stores them in Airtable and alerts the team about hot leads in Telegram.

**Stack:** Python · FastAPI · Claude API · n8n · Airtable · Telegram · Cloudflare Tunnel

## What it does

A lead submits a form. The system:

1. receives it via an **n8n webhook**;
2. sends the text to a **FastAPI service**, which asks **Claude** to classify the lead as `hot`, `warm` or `cold` and explain why;
3. saves the lead with its score and reason in **Airtable**;
4. sends a **Telegram alert** if the lead is `hot`;
5. sends an error alert to Telegram if the classification service is unavailable.

```
Form / client
     │  POST
     ▼
 n8n Webhook ──► HTTP Request ──► FastAPI /classify ──► Claude API
                     │                                     │
                     │◄──────── {classification, reason} ──┘
                     ▼
                 Airtable (create record)
                     ▼
                 IF classification == hot ──► Telegram alert
                 (HTTP Request error) ───────► Telegram error alert
```

## Python service

| Endpoint | Description |
|---|---|
| `GET /` | Web page for manual testing (HTML, CSS, JavaScript) |
| `GET /health` | Health check |
| `POST /classify` | Body: `{"message": "..."}`. Returns `{"classification": "hot|warm|cold", "reason": "..."}` |

Details:

- `X-API-Key` header authentication (secret stored in `.env`);
- request and response validation with Pydantic;
- the model reply is cleaned (markdown code fences removed), parsed as JSON and checked against an allowed set of values;
- the reply is read from text blocks only, so a leading `thinking` block from the model does not break parsing;
- explicit error codes: `401` (bad key), `422` (invalid input), `502` (model returned an unexpected format).

## Web interface

Open `http://127.0.0.1:8000/` for a simple page that sends a lead text to `/classify` and shows the result as a coloured `hot` / `warm` / `cold` label. The service key is typed into the page and is never stored or hard-coded in the frontend.

![Web interface](docs/web-ui.png)

## Tests

```bash
pip install -r requirements-dev.txt
python -m pytest
```

The tests cover the health check, the web page, authentication, input validation, a successful classification and a malformed model reply. The Claude API is mocked, so tests are free and fast.

## Run locally

```bash
python -m venv .venv
.venv\Scripts\activate            # Windows
pip install -r requirements.txt
cp .env.example .env              # then fill in your keys
uvicorn app:app --reload
```

Try it at `http://127.0.0.1:8000/docs`.

To let a cloud n8n instance reach the local service, expose it with a tunnel:

```bash
cloudflared tunnel --url http://127.0.0.1:8000
```

## n8n workflow

The exported workflow is in [`n8n/lead-classifier.json`](n8n/lead-classifier.json). Import it in n8n, then set your own credentials (Airtable, Telegram) and the service URL and `X-API-Key` in the HTTP Request node.

## Project structure

```
app.py            FastAPI service
classifier.py     LLM call, JSON cleaning and validation
static/           web interface (HTML, CSS, JavaScript)
tests/            pytest tests
examples/         first minimal API call
n8n/              exported n8n workflow
.env.example      environment variables template
```

## What I learned

- Calling an LLM API: system prompt, structured JSON output, handling malformed replies.
- Connecting systems through webhooks, REST APIs and authentication.
- Branching logic and error handling in n8n.
- Debugging across code, tunnels and cloud workflows.
- Connecting a frontend to a backend and tracing a 500 error from the browser to the server log.
- Writing tests with pytest and mocking an external API.
