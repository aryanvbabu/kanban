# High level steps for project

This plan is the working checklist for the Kanban MVP. Each part lists concrete tasks,
tests, and success criteria. The user must review and approve before implementation.

## Part 1: Plan

Checklist
- [ ] Review `AGENTS.md` and `docs/` for requirements and constraints
- [ ] Audit the existing frontend demo and document its structure in `frontend/AGENTS.md`
- [ ] Flesh out this plan with tasks, tests, and success criteria (this document)

Tests
- No tests; this is documentation-only.

Success criteria
- `docs/PLAN.md` is detailed and actionable
- `frontend/AGENTS.md` and `backend/AGENTS.md` describe current state
- User explicitly approves this plan

## Part 2: Scaffolding

Checklist
- [ ] Add Dockerfile and docker-compose for NextJS + FastAPI + SQLite
- [ ] Set up `backend/` FastAPI app with health check and sample API route
- [ ] Serve placeholder HTML at `/` to validate FastAPI static hosting
- [ ] Create `scripts/` start/stop scripts for Mac, Windows, Linux
- [ ] Add minimal backend tests (unit + API smoke)

Tests
- `pytest` unit tests for health endpoint
- API smoke test for sample JSON route
- Docker build + run script execution on each OS path (manual check)

Success criteria
- `scripts/` start server brings up Docker container locally
- `GET /` returns placeholder HTML
- `GET /api/health` returns 200 JSON

## Part 3: Add in Frontend

Checklist
- [ ] Configure NextJS build for static export
- [ ] Serve built frontend from FastAPI at `/`
- [ ] Ensure assets and routes resolve in container
- [ ] Extend unit + integration tests to cover basic render

Tests
- `npm test` for frontend unit tests
- Playwright smoke test against container `GET /`

Success criteria
- Kanban demo renders at `/` when running via Docker
- All frontend tests pass in CI/runtime

## Part 4: Fake user sign in experience

Checklist
- [ ] Add simple login screen gating the board
- [ ] Implement dummy auth with credentials `user` / `password`
- [ ] Add logout flow
- [ ] Persist session locally (cookie or localStorage)

Tests
- Unit tests for login form validation
- Playwright flow: login, view board, logout, board hidden

Success criteria
- Board is blocked without auth
- Login/logout works reliably with dummy credentials

## Part 5: Database modeling

Checklist
- [ ] Propose SQLite schema (users, boards, columns, cards, activity)
- [ ] Store schema as JSON in `docs/` with explanation
- [ ] Document migrations strategy and seed data
- [ ] Get user sign off on schema

Tests
- None beyond validation JSON format

Success criteria
- `docs/` contains schema JSON + narrative
- User approves schema

## Part 6: Backend

Checklist
- [ ] Implement SQLite DB initialization (create if missing)
- [ ] Build CRUD APIs for board/columns/cards
- [ ] Add auth guard for dummy user
- [ ] Add FastAPI unit tests for API routes

Tests
- `pytest` for board CRUD routes
- DB creation tested by deleting DB and re-running tests

Success criteria
- API supports read/write of a board for the user
- Tests pass locally and in container

## Part 7: Frontend + Backend

Checklist
- [ ] Replace local state with API-driven data
- [ ] Add API client with loading/error states
- [ ] Ensure drag/drop updates persist
- [ ] Add optimistic UI for card edits/moves

Tests
- Unit tests for API client
- Playwright tests for drag/drop persistence

Success criteria
- Board state persists after refresh
- UI reflects backend updates reliably

## Part 8: AI connectivity

Checklist
- [ ] Add OpenRouter client in backend using env var
- [ ] Create simple `/api/ai/ping` endpoint (2+2 test)
- [ ] Log and handle API errors gracefully

Tests
- Unit test with mocked OpenRouter response
- Manual smoke test using real API key

Success criteria
- AI endpoint returns expected response for 2+2
- Failures return clean error JSON

## Part 9: AI structured updates

Checklist
- [ ] Define structured output schema for board updates
- [ ] Send board JSON + user prompt to AI
- [ ] Parse response and apply updates to DB
- [ ] Add backend tests for structured update handling

Tests
- Unit tests for schema parsing and DB updates
- Mocked AI responses for add/move/edit cards

Success criteria
- Backend can update board based on AI output
- Invalid responses are rejected safely

## Part 10: AI sidebar UI

Checklist
- [ ] Add sidebar chat UI with history
- [ ] Connect to AI endpoint with streaming or polling
- [ ] Apply AI updates to board and refresh UI
- [ ] Add UX for errors and loading

Tests
- Playwright test for AI chat flow (mocked)
- UI snapshot for sidebar layout

Success criteria
- Sidebar available with full chat history
- Board updates appear automatically after AI response
