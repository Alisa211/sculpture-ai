# Sculpture AI

A full-stack prototype for developing sculpture concepts, exploring styles and collecting critiques. The React and TypeScript interface talks to a FastAPI backend. The backend coordinates jobs and can report progress over WebSockets.

## How a job moves through the application

1. The client starts a workflow through `POST /pipeline/run`.
2. It can check progress at `GET /pipeline/jobs/{run_id}` or listen on the `/pipeline/ws/{run_id}` WebSocket.
3. The client can pause or resume a run through `POST /pipeline/{run_id}/pause` and `POST /pipeline/{run_id}/resume`.

These routes are relative to the API prefix. See the [router](backend/app/api/router.py) and [workflow handlers](backend/app/api/v1/pipeline.py).

## Try the retrieval tests first

With Python 3.11 or newer, start at the repository root. These tests use the standard library and fake dependencies. They do not contact a model provider or database.

```sh
cd backend
python -m unittest discover -s tests -p "test_retrieval.py" -v
```

The tests cover missing matches, retrieval limits, result formatting, ordering, optional vision fields and provider timeouts. They do not measure retrieval quality.

## Local development

- **Frontend** — In `frontend/`, use Node.js 22.12+ and run `npm ci`, then `npm run dev`. Run `npm run build` to check the TypeScript build.
- **Backend** — From `backend/`, create a Python virtual environment and install dependencies with `python -m pip install -r requirements.txt`. Configure local settings using the example files as a guide. Use your own development PostgreSQL database with pgvector and a Redis instance. Run `alembic upgrade head` against the development database, then `python -m uvicorn app.main:app --reload`.
- **Model access** — Keep local configuration outside Git. Confirm which provider and fallback mode are active before interpreting generated output.

## Limitations

The embedding implementation is a simulation. A similarity field in the vision path uses a fixed placeholder. Neither should be used as a quality metric. The watsonx integration can fall back to mock responses. A useful next evaluation would compare retrieval against a keyword baseline on labelled queries.

See [retrieval logic](backend/app/services/rag_service.py) and [offline tests](backend/tests/test_retrieval.py).
