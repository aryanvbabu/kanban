# Backend overview

The backend is not implemented yet. It will be a Python FastAPI service that:
- Serves the built NextJS static frontend at `/`
- Exposes JSON APIs for Kanban board CRUD
- Uses SQLite for persistence (create DB if missing)
- Provides OpenRouter-backed AI endpoints for board updates

All backend code will live under `backend/`, with tests alongside the API
implementation.