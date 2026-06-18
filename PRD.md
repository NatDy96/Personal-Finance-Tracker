# PRD: PocketLedger — Local AI Personal Finance Tracker
version: 1.0 | status: draft | author: Nathan Dychengbeng | date: 2026-06

## OVERVIEW
type: full-stack web app, local-first, zero-cost AI categorisation
purpose: upload bank statement CSV, auto-categorise transactions via locally-hosted LLM, visualise spending
domain: personal finance / fintech
context: portfolio project, zero ongoing cost (no paid APIs, no cloud subscriptions), complements ASX Earnings Intelligence (cloud RAG) by proving the same AI competency works fully local and free
constraint: must run entirely on free/open-source tooling, no credit card or subscription required anywhere in the stack

## RELATIONSHIP_TO_EXISTING_PROJECTS
ASX_Earnings_Intelligence: cloud LLM (OpenAI), Pinecone (cloud vector DB), demonstrates working with managed AI infra
PocketLedger: local LLM (Ollama), local everything, demonstrates understanding AI architecture deeply enough to self-host
narrative: "built an AI system on managed cloud infra, then proved I understand it well enough to replicate locally with zero cost" — strong signal of depth over tool-dependency

## PROBLEM
- existing budgeting apps (Pocketbook, Frollo) require linking bank accounts via Open Banking/screen-scraping, raising privacy concerns for a portfolio project
- manual transaction categorisation in spreadsheets is tedious and error-prone
- most students do not want to pay for a budgeting subscription or expose real bank credentials to a third-party app
- no zero-cost, privacy-preserving, AI-categorised personal finance tool exists for casual/student use

## GOALS
1. Allow users to upload a bank statement CSV (no bank account linking, no OAuth, no real-time sync)
2. Automatically categorise each transaction using a locally-hosted LLM (no data leaves the user's machine)
3. Visualise spending by category, time period, and trend on an interactive dashboard
4. Operate with zero subscription cost and zero external API dependency
5. Demonstrate full-stack development, local AI integration, and data privacy-conscious design

## SUCCESS_METRICS
categorisation_accuracy: >85% of transactions correctly categorised (manual spot-check against 100 transactions)
processing_time: <30 seconds to categorise 200 transactions on a standard laptop (CPU inference)
zero_cost_verification: $0 spend across entire stack, confirmed via no API keys for paid services anywhere in codebase
csv_compatibility: successfully parses statement exports from at least 3 major AU banks (CBA, ANZ, NAB formats)
dashboard_usability: user can view categorised spending breakdown within 60 seconds of CSV upload

## SCOPE_IN (MVP)
- CSV upload (drag and drop or file picker)
- CSV parsing supporting common AU bank export formats (date, description, amount columns, varying header names)
- local LLM categorisation via Ollama (category: groceries, rent, utilities, entertainment, transport, dining, shopping, income, other)
- transaction list view with editable category (user can correct AI categorisation)
- dashboard: spending by category (pie/donut chart), spending over time (line/bar chart), top merchants
- local storage only (SQLite file, no cloud database)
- re-categorisation correction feedback loop (optional: store corrections to improve prompt examples over time)

## SCOPE_OUT
- bank account linking / Open Banking integration
- multi-user accounts or authentication (single-user local tool for MVP)
- mobile app
- recurring transaction detection / subscription tracking (post-MVP)
- budget goal setting and alerts (post-MVP)
- multi-currency support

## TECH_STACK
frontend: React + TypeScript + Tailwind CSS
charts: Recharts
backend: Python Flask
csv_parsing: Pandas
local_llm_runtime: Ollama (running Llama 3.2 3B or Mistral 7B — both free, run on CPU)
embeddings: not required for MVP (simple classification, not retrieval)
database: SQLite (file-based, zero hosting cost, ships with the app)
containerisation: Docker + Docker Compose (optional — also runnable via plain Python venv for zero-friction local setup)
ci_cd: GitHub Actions (test suite only, no deployment needed since app runs locally)
hosting: none required — explicitly a local-run application; optional: deploy a read-only demo with synthetic sample data to Railway/Render for portfolio viewing

## ARCHITECTURE

### high_level_flow
1. user uploads CSV via React frontend
2. Flask backend receives file, Pandas parses rows into structured transaction objects (date, description, amount)
3. backend normalises description text (strip merchant codes, extra whitespace)
4. for each transaction (or batched), backend sends description + amount to local Ollama instance with a categorisation prompt
5. Ollama returns category label (constrained to a fixed enum via prompt instruction)
6. categorised transactions written to SQLite
7. frontend fetches categorised data, renders transaction list + dashboard charts
8. user can manually correct any miscategorised transaction inline; correction saved back to SQLite

### local_llm_categorisation_prompt_design
approach: few-shot prompt with fixed category enum, batch processing where possible to reduce inference calls
system_prompt: "Categorise this bank transaction into exactly one of: Groceries, Rent, Utilities, Entertainment, Transport, Dining, Shopping, Income, Other. Respond with only the category name."
batching_strategy: send transactions in batches of 10-20 with structured JSON output request to reduce total Ollama calls (single large prompt vs one call per transaction)
fallback: if Ollama returns an invalid category (not in enum), default to "Other" and flag for manual review

### csv_parsing_strategy
challenge: AU banks export different column names and date formats (CBA: "Date, Amount, Description, Balance"; ANZ: varies)
approach: column auto-detection via header matching + heuristics (look for date-like column, numeric amount column, text description column)
fallback: if auto-detection fails, prompt user to manually map columns via a simple UI (select which column is date/amount/description)

## FUNCTIONAL_REQUIREMENTS

### upload_and_parsing
FR-01 [must]: user can upload a CSV file via drag-and-drop or file picker
FR-02 [must]: backend auto-detects date, amount, description columns for at least 3 AU bank formats
FR-03 [should]: manual column mapping UI shown if auto-detection fails
FR-04 [must]: parsed transactions displayed in a table before categorisation begins (sanity check step)

### categorisation
FR-05 [must]: each transaction sent to local Ollama instance for category prediction
FR-06 [must]: categorisation constrained to fixed enum of 9 categories
FR-07 [must]: invalid/unparseable LLM responses default to "Other" and are flagged
FR-08 [should]: batch processing to minimise total LLM calls and processing time

### review_and_correction
FR-09 [must]: user can view all transactions with their assigned category in a table
FR-10 [must]: user can manually change any transaction's category via dropdown
FR-11 [should]: corrected categorisations stored separately to track AI accuracy over time

### dashboard
FR-12 [must]: pie or donut chart showing spending breakdown by category
FR-13 [must]: line or bar chart showing spending trend over time (by week/month)
FR-14 [should]: top 5 merchants by total spend
FR-15 [could]: month-over-month comparison view

## NON_FUNCTIONAL_REQUIREMENTS
zero_cost: no paid API keys, no cloud subscriptions, no usage-based billing anywhere in the stack
privacy: all data processing happens locally; no transaction data ever leaves the user's machine
processing_time: <30s for 200 transactions on standard laptop CPU (no GPU required)
setup_time: <15 minutes from clone to running app (Ollama install + pip/npm install + run)
offline_capable: app fully functional with no internet connection once Ollama model is downloaded
data_portability: SQLite file can be backed up/moved trivially; no vendor lock-in

## BUILD_PHASES

phase_1 [week 1] csv_pipeline:
  goal: working CSV upload, parsing, and storage, no AI yet
  tasks:
    - set up Flask backend with file upload endpoint
    - build Pandas-based CSV parser with column auto-detection for CBA/ANZ/NAB sample formats
    - SQLite schema: transactions table (id, date, description, amount, category, is_corrected)
    - basic React upload UI + transaction table view
  milestone: CSV uploads successfully, transactions parsed and stored, viewable in a table with "Uncategorised" placeholder

phase_2 [week 2] local_ai_categorisation:
  goal: working local LLM categorisation
  tasks:
    - install and test Ollama locally with Llama 3.2 3B or Mistral 7B
    - design and test categorisation prompt with sample transactions, iterate for accuracy
    - implement batching logic to send multiple transactions per Ollama call
    - integrate Ollama calls into the upload pipeline (categorise immediately after parsing)
    - handle invalid responses with "Other" fallback + flagging
  milestone: uploaded transactions automatically categorised with >80% accuracy on manual spot-check

phase_3 [week 3] dashboard_and_correction:
  goal: full dashboard, manual correction, polish
  tasks:
    - build Recharts visualisations: category breakdown pie chart, spending over time chart, top merchants list
    - implement inline category correction in the transaction table
    - store corrections separately, calculate and display categorisation accuracy stat
    - polish UI, write README with setup instructions emphasising zero-cost/local-first design
    - record demo GIF showing upload -> categorise -> dashboard flow
  milestone: fully functional local app, demo-ready, documented

## SAMPLE_DATA_FOR_TESTING
approach: generate synthetic CSV files mimicking CBA/ANZ/NAB export formats with realistic but fake transaction data (do not use real personal bank data in any public repo or demo)
fields_to_synthesise: dates spanning 2-3 months, realistic AU merchant names (Woolworths, Coles, Uber, Netflix, JB Hi-Fi, etc.), realistic amount ranges per category
tool: write a small Python script to generate 200-300 synthetic transactions for testing and demo purposes

## RISKS
ollama_inference_speed_on_low_spec_laptop: medium likelihood, medium impact — use smallest viable model (Llama 3.2 3B); batch requests; set realistic processing time expectations in README
csv_format_variability_across_banks: high likelihood, medium impact — start with 3 well-documented formats (CBA/ANZ/NAB), build manual column mapping as a reliable fallback
categorisation_accuracy_below_target: medium likelihood, medium impact — iterate prompt with few-shot examples; allow easy manual correction so the tool remains useful even if not perfect
demo_without_real_data: low likelihood, low impact — synthetic data generation script solves this directly; never commit real financial data to a public repo
