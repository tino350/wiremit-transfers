# Wiremit Transfers

A small money-transfer service: PostgreSQL + Flask API + a professional web page to create, view and cancel transfers.

## Where I focused (and why)
**Web interface + API correctness.** Transfers are money, so I put effort into (1) validation and exact `Decimal` maths, (2) database rules that make bad data impossible, and (3) a clean web page so the whole flow is easy to demo. DevOps is covered too: Docker, one-command start and CI.

## Start it (one command)
```bash
cp .env.example .env        # set your own POSTGRES_PASSWORD
docker compose up --build
```
Open **http://localhost:8000** (web page) — the API is on the same address. The database is created from `schema.sql` and `seed.sql` on first start. To reset the data: `docker compose down -v`.

## Run the tests
```bash
pip install -r requirements.txt
pytest -q
```
23 tests: fee rules, and the API (create, invalid input, get/404, cancel/409, list + filter, health). Tests use a throwaway SQLite file so they need no server; CI additionally loads `schema.sql`, `seed.sql` and `queries.sql` into real PostgreSQL.

## API
| Endpoint | Purpose |
|---|---|
| `GET /health` | `{"status":"ok"}`, or 503 if the DB is unreachable |
| `POST /transfers` | `{customerId, recipientId, amount}` → 201 PENDING transfer, or 400 with a clear message |
| `GET /transfers/{id}` | One transfer, or 404 |
| `PATCH /transfers/{id}/cancel` | Cancels PENDING; 409 otherwise |
| `GET /customers/{id}/transfers?status=` | Newest first, optional filter |

(`GET /customers` and `GET /customers/{id}/recipients` exist only to feed the web page.)

## Files
`schema.sql` · `seed.sql` (3+ customers, 4+ recipients, 12 transfers) · `queries.sql` (a, b, c) · `app/fees.py` · `app/__init__.py` · `app/static/index.html` · `Dockerfile` · `docker-compose.yml` · `.env.example` · `.github/workflows/ci.yml`

## Decisions
- **Fee fix:** the original used 0.3 (30%) not 0.03, wrote `fee == 2` (a comparison, so the minimum never applied), and `round()` dropped the cents. Now: 3%, minimum $2, `Decimal`, rounded half-up to cents.
- **Recipient belongs to customer** is enforced in the database with a composite foreign key, not only in code.
- **Cancel is one atomic `UPDATE … WHERE status='PENDING'`**, so two simultaneous cancels cannot both succeed.
- Money is `NUMERIC(12,2)`; status is a `CHECK` constraint.

## Proud of / would improve
- **Proud of:** the composite foreign key plus atomic cancel — correctness lives in the database, not just the code.
- **Improve:** add authentication, idempotency keys on `POST /transfers` (avoid double-submits), database migrations (Alembic), pagination, and a background job that moves PENDING transfers to PAID/FAILED.

## Demo script (Task 5)
1. `docker compose up --build` → open the page.
2. Create a transfer ($100 → fee $3, total $103).
3. Try $5 or $5000 → clear error toast.
4. Cancel a PENDING transfer; cancel it again → 409 message.
5. Show the three queries: `docker compose exec db psql -U wiremit -d wiremit -f /dev/stdin < queries.sql`
