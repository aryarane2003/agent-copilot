# Agent Copilot

A document Q&A assistant powered by a tool-calling agent. Upload documents, ask questions, and watch the agent search, reason, and cite its sources step by step.

**Stack:** FastAPI · PostgreSQL + pgvector · Redis · React + TypeScript · Docker Compose · GitHub Actions

## Run locally

```bash
cp .env.example .env        # add your ANTHROPIC_API_KEY and a JWT_SECRET
docker compose up --build
```

- Web UI: http://localhost:5173
- API docs: http://localhost:8000/docs

### Configuration and security

Set `ENVIRONMENT=production` when deploying. In production the API **refuses to start** unless `JWT_SECRET` is a random value of at least 32 characters (the placeholder values shipped in this repo are rejected). Generate one with:

```bash
python3 -c "import secrets; print(secrets.token_urlsafe(48))"
```

In `development` (the default) the built-in dev secret is allowed so the project runs out of the box.

## Architecture

```
React (SSE stream) ──> FastAPI ──> Agent loop ──> Claude API
                          │            │
                          │            └── tools: search_docs (pgvector)
                          ├── Postgres  (users, documents, chunks, agent runs)
                          └── Redis     (per-user rate limiting)
```

## Status

- [x] Auth (JWT), Postgres + pgvector, Redis rate limiting
- [x] Agent loop with step limit and per-step tracing
- [x] SSE streaming to the React UI
- [ ] Document upload and background ingestion (chunk + embed)
- [ ] Vector retrieval in `search_docs`
- [ ] Alembic migrations
- [ ] Evals and more tests

## Design decisions

_To fill in as you build: why pgvector instead of a separate vector DB, how the agent bounds its steps, how user data is isolated._
