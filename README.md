# AI Research Paper Analysis and Research Assistant

A local-first research workspace built with React, FastAPI, SQLAlchemy/SQLite, ChromaDB, LangChain, and Ollama. A **single request-routing research agent** chooses a reusable tool for summaries, methodology extraction, comparison, candidate gap analysis, literature reviews, and document-grounded questions.

## What is implemented

- React/Vite dashboard with paper upload/library, document-grounded chat, analysis, comparison, candidate gaps, literature review drafts, references, analytics, model selection, responsive layout, and light/dark themes.
- FastAPI routes documented at `/docs`, SQLite records, PDF upload validation, extracted text chunks with page numbers, and persistent ChromaDB indexing.
- Ollama through LangChain with `qwen2.5:3b` and `llama3.2:3b`, plus optional Gemini 3.5 Flash-Lite through Google's Gemini API. `nomic-embed-text` is used only for embeddings.
- RAG answers cite retrieved paper names and page numbers. If nothing is retrieved, the API explains that evidence is insufficient.
- Extracted bibliography entries retain their original reference line and mark missing DOI/year as `Not found`; Crossref search is an optional metadata utility and identifies its results as external metadata.
- PDF export for saved summaries, text export for literature drafts and reference lists.

## Important scope and safety notes

- The supplied architecture is implemented as a single tool router, not multiple agents. Tool choice uses explicit intent rules; the selected LLM produces the analysis. This keeps the workflow easy to inspect.
- Email/password registration and login issue revocable bearer sessions. Workspace APIs require a valid session and scope papers, chat history, references, analyses, and candidate gaps to the signed-in account. This remains a local demo and should be reviewed before exposing it to the public internet.
- Image-only/scanned PDFs are reported as requiring OCR; OCR is not included.
- Paper title defaults to the uploaded filename. Authors, year, DOI, and abstract remain `Not found` unless supplied; the app does not invent them. The dashboard only charts metadata actually present.
- Generated research gaps are candidates, not originality claims. Verify them manually against the literature.
- No prediction model is included because the app has no genuine performance dataset. This project analyzes research papers rather than fabricating training data.
- DOCX export, external search UI, and profile editing are not included in this starter version. API/UI features listed above are connected to live backend routes.

## Requirements

Install on Windows:

1. Python 3.11 (or another supported current Python 3 version) from [python.org](https://www.python.org/downloads/windows/). Select **Add Python to PATH** during setup.
2. Node.js LTS from [nodejs.org](https://nodejs.org/).
3. Ollama from [ollama.com/download/windows](https://ollama.com/download/windows).
4. VS Code (optional but recommended).

Open PowerShell in the project folder. Pull the two local Ollama chat models and the embedding model:

```powershell
ollama pull qwen2.5:3b
ollama pull llama3.2:3b
ollama pull nomic-embed-text
```

Ollama normally runs in the background. Confirm it is available:

```powershell
ollama list
```

Gemini is optional. Create a Gemini API key in Google AI Studio and set `GEMINI_API_KEY` in `backend/.env`; never put it in frontend code. Gemini sends selected paper text and prompts to Google's API. The local Ollama models keep those requests on the device. Gemini uses `gemini-3.5-flash-lite` through the generateContent API.

## Backend setup

In a VS Code terminal, from the project root:

```powershell
cd backend
py -3.11 -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
uvicorn main:app --reload
```

For the project-local portable Python runtime used in this workspace, start the backend from `backend/` with:

```powershell
..\.python\python.exe -m uvicorn main:app --host 127.0.0.1 --port 8000
```

If PowerShell blocks activation, run this once for the current terminal, then activate again:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

The API is at `http://localhost:8000`; interactive documentation is at `http://localhost:8000/docs`. A local SQLite database and Chroma files are created under `backend/` on first use. Uploaded PDFs are stored under `backend/uploads/`.

## Frontend setup

Open a **second terminal** from the project root:

```powershell
cd frontend
npm install
npm run dev
```

Open the Vite URL printed in that terminal, normally `http://localhost:5173`. Keep both terminals and Ollama running while using the app. If your backend address changes, set `VITE_API_URL` in `frontend/.env` (for example `VITE_API_URL=http://localhost:8000/api`) and restart Vite.

## Suggested first run

1. Open the web app and create an account, or sign in to an existing account.
2. Confirm `http://localhost:8000/api/health` responds with `{"status":"ok",...}`.
3. Open **Settings** and select an installed model (Qwen is the default).
4. Upload text-based research PDFs (up to 30 MB each).
5. Generate a summary or methodology extraction, or select papers in **Research assistant** and ask a grounded question.
6. Use two or more papers for comparisons and candidate gap analysis.
7. Review reference lines and generated claims against the source PDFs before citing them.

## API routes

| Area | Routes |
| --- | --- |
| Health | `GET /api/health` |
| Authentication | `POST /api/auth/register`, `POST /api/auth/login`, `GET /api/auth/me`, `POST /api/auth/logout` |
| Papers | `POST /api/papers/upload`, `GET /api/papers`, `GET /api/papers/{id}`, `POST /api/papers/{id}/reindex`, `DELETE /api/papers/{id}` |
| Analysis | `POST /api/analyze/summary`, `/methodology`, `/limitations`; `GET /api/analyze/export?paper_id=1&kind=summary` |
| Compare / gaps / literature | `POST /api/compare`, `POST /api/research-gaps/analyze`, `POST /api/literature-review/generate` |
| Chat | `POST /api/chat`, `GET /api/chat/history`, `DELETE /api/chat/history` |
| References | `GET /api/references`, `POST /api/references/extract?paper_id=1`, `GET /api/references/export?style=IEEE` |
| Analytics / models | `GET /api/analytics`, `GET /api/models`, `POST /api/models/select` |

Example API request body for a summary:

```json
{ "paper_ids": [1], "mode": "detailed" }
```

## Project structure

```text
backend/
  agents/            Single request router and research tools
  database/          SQLAlchemy engine and session
  models/            SQLite tables
  routers/           FastAPI route groups
  services/          Ollama, PDF, RAG, and export services
  uploads/           Uploaded PDFs (created at runtime)
  chroma_db/         Persistent vector index (created at runtime)
  main.py            FastAPI entry point
frontend/
  src/components/    Layout and shared UI
  src/context/       Theme state
  src/pages/         Dashboard and research workflows
  src/services/      HTTP API client
```

## Troubleshooting

- **Model call fails:** check Ollama is running with `ollama list`; pull the selected model and retry.
- **Embedding call fails:** run `ollama pull nomic-embed-text` and keep Ollama running during uploads and chat.
- **PDF says no selectable text:** it likely contains page images; OCR is not configured.
- **Frontend cannot reach API:** start Uvicorn and check `CORS_ORIGINS` in `backend/.env`.
- **PowerShell cannot run `npm`:** use `npm.cmd install` and `npm.cmd run dev`, or adjust the local script execution policy as appropriate.

## Verification

Run the frontend production build with:

```powershell
cd frontend
npm run build
```

Backend startup requires the Python environment and dependencies above. This codebase does not claim to have been tested against Ollama models or real research PDFs on a machine where those services are absent.
