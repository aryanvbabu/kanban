# Frontend overview

This frontend is a NextJS App Router demo that renders a single Kanban board with
local state only. It is a static-only prototype intended to be wired into the FastAPI
backend later.

## Structure

- `src/app/layout.tsx` defines global fonts, metadata, and wraps the app.
- `src/app/page.tsx` renders the `KanbanBoard` component.
- `src/components/` contains the Kanban UI pieces:
  - `KanbanBoard.tsx` owns state, drag/drop, and column/card actions.
  - `KanbanColumn.tsx` renders a droppable column and card list.
  - `KanbanCard.tsx` renders draggable cards.
  - `KanbanCardPreview.tsx` renders the drag overlay preview.
  - `NewCardForm.tsx` handles adding new cards.
- `src/lib/kanban.ts` stores initial demo data and helper functions
  (`moveCard`, `createId`).
- `src/app/globals.css` contains theme tokens and base styles.

## State management

The board uses React local state and `@dnd-kit` for drag-and-drop. No persistence
or API integration exists yet.

## Tests

- Unit tests use Vitest and React Testing Library
  (`src/components/KanbanBoard.test.tsx`, `src/lib/kanban.test.ts`).
- Playwright E2E tests live in `tests/kanban.spec.ts`.
