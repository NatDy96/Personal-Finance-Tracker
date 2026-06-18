# CLAUDE.md

This file gives Claude Code the context it needs to work effectively in this repository. Read this before making changes.

## Project

PocketLedger — a local-first personal finance tracker. Users upload a bank statement CSV, a locally-hosted LLM (via Ollama) categorises each transaction, and a React dashboard visualises spending. No paid APIs, no cloud subscriptions, no external data transmission. Full spec lives in `PRD.md` at the repo root — read it before implementing any new feature, since it defines scope, requirements, and phase ordering.

## Core constraint (non-negotiable)

This project must run entirely on free, local, open-source tooling. Specifically:
- No paid API keys anywhere in the codebase (no OpenAI, no Anthropic, no Pinecone, no anything billed)
- No cloud database — SQLite only
- LLM inference via Ollama only, running locally
- No real personal financial data ever committed to the repo, used in tests, or included in demos — use the synthetic data generator in `scripts/generate_sample_data.py`

If a task seems to require a paid service, stop and flag it rather than adding it. This is the single most important constraint on the entire project — it is the point of the project.

## Tech stack

- Frontend: React + TypeScript + Tailwind CSS
- Charts: Recharts
- Backend: Python Flask
- CSV parsing: Pandas
- Local LLM: Ollama (Llama 3.2 3B or Mistral 7B)
- Database: SQLite
- Containerisation: Docker + Docker Compose (optional path; a plain venv + npm install path must also work for zero-friction local setup)

## Repo structure

```
backend/
  app.py                 # Flask entrypoint
  parsing/               # CSV column detection + normalisation
  categorisation/         # Ollama prompt construction, batching, response parsing
  models.py               # SQLite schema (transactions table)
  routes/
frontend/
  src/
    components/
    pages/
    api/                   # fetch wrappers to Flask backend
scripts/
  generate_sample_data.py  # synthetic CSV generator — never use real bank data
PRD.md
CLAUDE.md
docker-compose.yml
```

Adjust this section as the structure solidifies — keep it accurate, since this is the map Claude Code uses to find things.

## Commands

```bash
# Backend
cd backend && python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
flask run

# Frontend
cd frontend && npm install && npm run dev

# Ollama (must be running before categorisation will work)
ollama pull llama3.2:3b
ollama serve

# Tests
cd backend && pytest
cd frontend && npm test

# Generate synthetic test data
python scripts/generate_sample_data.py --rows 250 --bank cba
```

If any of these commands are wrong or out of date, fix this section — it should always reflect reality.

## Conventions

- Python: follow PEP 8, type hints on all function signatures, docstrings on public functions
- TypeScript: strict mode on, no `any` unless genuinely unavoidable (and comment why)
- All currency amounts handled as integers (cents) internally, never floats, to avoid rounding errors — convert to dollars only at display time
- Category enum is fixed and lives in one place (`backend/categorisation/categories.py`), imported everywhere else — never hardcode the category list in multiple files
- Commit messages: short imperative present tense ("Add CSV column auto-detection", not "Added" or "Adding")

## Git workflow

After completing each step within a build phase (per `PRD.md`'s `BUILD_PHASES`), once all relevant tests have been run and confirmed passing (backend `pytest`, frontend build/type-check, and any manual smoke test called for by that step): commit the change with a short imperative-present-tense message and push to `main`. Do this at the end of each step, not just at the end of a whole phase — each commit should represent one verified, working increment. Never commit or push if tests are failing or verification hasn't been done yet.

## Categorisation logic — read before touching

The category enum is fixed: Groceries, Rent, Utilities, Entertainment, Transport, Dining, Shopping, Income, Other. Do not add categories without updating `PRD.md` first — the dashboard chart logic and corrections tracking both assume this exact fixed set.

Ollama calls should be batched (10-20 transactions per call) per the PRD's `batching_strategy` — do not refactor to one-call-per-transaction without checking the processing time NFR (under 30 seconds for 200 transactions) first.

If Ollama returns a category outside the fixed enum, the fallback is always "Other" plus a flag for manual review — this fallback must never silently fail or throw, since transaction processing for the rest of the batch must continue.

## CSV parsing — read before touching

Column auto-detection currently targets CBA, ANZ, and NAB export formats (see PRD `csv_parsing_strategy`). If you're asked to add a new bank format, add a new heuristic to `backend/parsing/` rather than rewriting the detection logic — keep formats isolated so one bank's quirks don't break another's.

If auto-detection fails, the correct behaviour is to show the manual column-mapping UI, not to guess or throw an unhandled error.

## What not to do

- Do not add a real bank account linking flow (Open Banking, screen-scraping, OAuth to a bank) — this is explicitly out of scope per the PRD and is a privacy/security can of worms not worth opening for this project
- Do not add user authentication — this is a single-user local tool for MVP
- Do not introduce a cloud database, cloud LLM API, or any paid dependency, ever, without flagging it to the user first and explaining why the local-first constraint can't be met another way
- Do not commit any `.csv` file containing data that looks like real transaction history — only synthetic data generated by the script in `scripts/`
- Do not skip writing a test when adding new parsing or categorisation logic — these two areas are the most failure-prone parts of the app and need coverage

## When you're unsure

Check `PRD.md` first — it has detailed functional requirements (FR-01 through FR-15), non-functional requirements, and explicit scope-in/scope-out lists. If something isn't covered there or seems to conflict with the zero-cost constraint, ask rather than assume.