# OnboardFlow

AI-assisted customer onboarding for banks: turning manual document data entry into validated, pre-filled applications.

## The problem

In many banks, back-office staff open customer documents (ID, salary certificate, address proof) in a document system and re-type the data into the account-opening application. This takes about [60/90] minutes per application and introduces typing errors.

## The goal

OnboardFlow reads customer documents, extracts the fields with an LLM, validates them against business rules, and pre-fills the application for a maker-checker review, with a confidence score and source for every field.

## Status

| Stage | Status |
| --- | --- |
| API service with health check | ✅ Done |
| Validation of salary certificates (including a 90-day recency rule) | ✅ Done |
| Automated tests + CI on every push | ✅ Done |
| Docker container | ✅ Done |
| LLM extraction from PDF documents | 🔜 Next |
| Cross-document checks and policy rules (RAG) | 🔜 Planned |
| Evaluation suite in CI | 🔜 Planned |

## Run locally

```bash
python -m venv .venv
.venv\Scripts\Activate.ps1        # Windows
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000/docs

## Run with Docker

```bash
docker build -t onboardflow .
docker run -d -p 8080:8000 onboardflow
```

## Run tests

```bash
python -m pytest -v
```

## Tech stack

Python, FastAPI, Pydantic, pytest, Docker, GitHub Actions