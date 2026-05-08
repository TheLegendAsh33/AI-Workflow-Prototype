# AI Workflow Assistant

A production-oriented FastAPI backend prototype for AI workflow orchestration. It accepts natural language tasks, runs them through a five-step prompt pipeline, and returns structured, business-ready responses backed by an LLM API.

The project is designed to be beginner-friendly while leaving a clean path to enterprise upgrades such as provider abstraction, observability, retrieval, tool calling, authentication, and workflow persistence.

## What it includes

- FastAPI backend with async endpoints
- Modular prompt pipeline
  - Input preprocessing
  - Context enrichment
  - Structured prompt generation
  - LLM response generation
  - Response formatting
- OpenAI Responses API integration through environment variables
- Retry handling with exponential backoff
- Centralized config management with `pydantic-settings`
- Logging and structured error responses
- Few-shot prompting, system prompts, and context injection
- Example use cases
  - Query resolution assistant
  - Task automation workflow
  - Email drafting
  - Knowledge assistant
- Lightweight tests for health and formatting behavior

## Tech stack

- Python 3.11+
- FastAPI
- httpx
- Pydantic v2
- Tenacity
- OpenAI Responses API

## Project structure

```text
.
├── app
│   ├── api
│   │   ├── router.py
│   │   └── routes
│   │       ├── health.py
│   │       ├── query.py
│   │       └── workflow.py
│   ├── core
│   │   ├── config.py
│   │   ├── exceptions.py
│   │   └── logging.py
│   ├── models
│   │   ├── common.py
│   │   ├── query.py
│   │   └── workflow.py
│   ├── prompts
│   │   ├── examples.py
│   │   ├── system_prompts.py
│   │   └── templates.py
│   ├── services
│   │   └── llm_service.py
│   ├── utils
│   │   ├── context.py
│   │   ├── formatting.py
│   │   └── preprocessing.py
│   ├── workflows
│   │   ├── engine.py
│   │   └── registry.py
│   └── main.py
├── tests
│   ├── test_formatting.py
│   └── test_health.py
├── .env.example
├── .gitignore
├── README.md
└── requirements.txt
```

## Architecture overview

### 1. Input preprocessing

The request is normalized and lightly analyzed for:

- intent
- keywords
- ambiguity warnings

### 2. Context enrichment

The workflow engine combines:

- use-case guidance
- user context
- optional context snippets
- workflow constraints and variables
- request metadata

### 3. Structured prompt generation

Prompt building uses:

- a base system prompt
- use-case-specific system instructions
- few-shot examples
- optimization notes
- a structured user prompt block

### 4. LLM response generation

The OpenAI service sends the prompt to the Responses API, requests a JSON-schema-based output, and retries transient failures automatically.

### 5. Response formatting

The response is parsed into a stable structure:

- `summary`
- `answer`
- `action_items`
- `assumptions`
- `confidence`

The backend also returns a readable `response_text` plus `pipeline_trace` metadata for debugging and observability.

## Setup

### 1. Create a virtual environment

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### 2. Install dependencies

```powershell
pip install -r requirements.txt
```

### 3. Configure environment variables

Copy `.env.example` to `.env` and update the values.

Required:

- `OPENAI_API_KEY`

Recommended defaults:

- `OPENAI_MODEL=gpt-5.4-mini`
- `REASONING_EFFORT=low`
- `PROMPT_OPTIMIZATION_ROUNDS=2`

### 4. Run the API

```powershell
uvicorn app.main:app --reload
```

The app will be available at:

- `http://127.0.0.1:8000`
- Swagger UI: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`

## API endpoints

### `GET /health`

Checks whether the service is up and whether the LLM credentials are configured.

Example response:

```json
{
  "status": "healthy",
  "app_name": "AI Workflow Assistant",
  "version": "0.1.0",
  "environment": "development",
  "provider": "openai",
  "model": "gpt-5.4-mini",
  "llm_configured": true
}
```

### `POST /query`

Use this for general AI-assisted question answering, email drafting, and knowledge help.

Example request:

```json
{
  "task": "Draft a friendly follow-up email to a customer whose onboarding call was postponed.",
  "use_case": "email_drafting",
  "user_context": {
    "company": "Northwind Labs",
    "account_manager": "Avery"
  },
  "context_items": [
    "The customer postponed because their IT admin was unavailable.",
    "We want to offer two new meeting windows next week."
  ],
  "tone": "warm, concise, and professional",
  "desired_output": "Provide a subject line and the email body.",
  "max_output_tokens": 700
}
```

Example response:

```json
{
  "request_id": "7abf7652-2e9f-4f82-8cb4-6bca759bb0f3",
  "success": true,
  "use_case": "email_drafting",
  "provider": "openai",
  "model": "gpt-5.4-mini",
  "response_text": "Summary\nA polished follow-up email is ready.\n\nAnswer\nSubject: Rescheduling your onboarding call\n\nHi ...",
  "formatted_response": {
    "summary": "A polished follow-up email is ready.",
    "answer": "Subject: Rescheduling your onboarding call\n\nHi ...",
    "action_items": [
      "Confirm the two time windows before sending",
      "Personalize the greeting with the customer name"
    ],
    "assumptions": [
      "The sender wants to keep the tone warm and solution-oriented."
    ],
    "confidence": "high"
  },
  "pipeline_trace": [
    {
      "step": "input_preprocessing",
      "duration_ms": 1,
      "notes": ["intent=email_composition", "keywords=6"]
    }
  ],
  "metadata": {
    "intent": "email_composition",
    "keywords": ["draft", "friendly", "follow-up"],
    "warnings": [],
    "usage": {},
    "llm_response_id": "resp_123"
  }
}
```

### `POST /workflow`

Use this for workflow planning and task automation requests.

Example request:

```json
{
  "workflow_name": "lead_handoff_workflow",
  "goal": "Design a workflow for validating inbound leads and routing enterprise accounts to the sales team.",
  "use_case": "task_automation",
  "steps": [
    "Capture form submission",
    "Validate company size and email domain",
    "Route qualified leads to sales"
  ],
  "constraints": [
    "Route only accounts with more than 200 employees to enterprise sales.",
    "Create a manual review path for missing firmographic data."
  ],
  "variables": {
    "crm": "HubSpot",
    "sla": "15 minutes"
  },
  "context_items": [
    "Marketing wants immediate routing for high-value leads.",
    "Operations needs an audit trail for manual overrides."
  ]
}
```

## Running tests

```powershell
pytest
```

## How to extend this prototype

- Add more providers behind the `services` abstraction
- Add authentication and rate limiting
- Store workflow history in Redis or PostgreSQL
- Add retrieval from documents or vector stores during context enrichment
- Introduce tool calling for downstream systems such as email, CRM, or ticketing platforms
- Add tracing and metrics with OpenTelemetry

## Notes on the LLM integration

This project uses the OpenAI Responses API and requests structured JSON output using a JSON schema so the backend can format responses reliably. The default model in `.env.example` is `gpt-5.4-mini`, but you can swap in another supported Responses API model through `OPENAI_MODEL`.
