# Database approach

The backend uses SQLite with a simple relational model focused on a single board
per user (for the MVP). The schema is captured in `docs/database-schema.json`.

## Tables

- `users`: one row per user. For MVP, a single demo user is created.
- `boards`: one board per user (enforced by unique index on `user_id`).
- `columns`: fixed columns for the board, ordered by `position`.
- `cards`: cards assigned to columns and ordered by `position`.
- `activity`: optional audit trail for AI or user actions.

## IDs and timestamps

- IDs are stored as text UUIDs or application-generated IDs.
- Timestamps are ISO-8601 strings stored as text for simplicity.

## Migration strategy

For the MVP, the app will create tables on startup if missing. If the schema
changes later, we will add a lightweight migration script to update the local
SQLite file in place.

## Seed data

On first run, a default user and a single board with five columns will be
created if they do not exist.
