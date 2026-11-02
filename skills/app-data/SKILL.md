---
name: app-data
description: Handle the database and data layer well — schema design, migrations, indexing, safe queries, transactions, soft-delete, PostGIS, backups, and least-privilege. Use when designing tables or a schema, writing queries or an ORM layer, adding migrations, modelling relationships, handling geo/PostGIS data, or fixing slow/unsafe database code. Locks the data decisions so there's nothing to re-research. Pairs with app-validation (at the boundary) and app-security (SQLi, least privilege).
---

# Data layer & database

The database is the last line of integrity, not just a bucket the app writes to. Constraints live
*in* the DB; queries are always parameterized; deletes are reversible to match the product's undo
UX. Soft-delete here is the backend of the `ux-feedback` undo/trash pattern — the same decision,
top to bottom.

## Locked decisions (the algorithm)
| Fork | Choice |
|---|---|
| Engine | **PostgreSQL** default (+ **PostGIS** for geo); SQLite for tiny/local/embedded only |
| Schema changes | **migrations always** — versioned, reversible, in version control; never hand-edit a prod schema |
| Queries | **parameterized / ORM bindings only** — never string-concatenate SQL (SQLi; see app-security) |
| Normalization | 3NF by default; denormalize only with a logged reason |
| Constraints | put them in the DB: `NOT NULL`, `UNIQUE`, foreign keys, `CHECK`, defaults — app code is not enough |
| Indexes | index every FK and every column you filter/sort/join on; watch **N+1** (eager-load relations) |
| Deletes | **soft-delete** (`deleted_at`) to back the undo/trash UX; scheduled hard-purge after the window |
| Transactions | wrap multi-step writes; **idempotency keys** for external side effects (payments, emails) |
| Keys | bigint PK internally; UUID/ULID for public-facing ids (don't leak counts/sequence) |
| Money / time | `numeric`/`decimal` for money; `timestamptz` UTC; `created_at`/`updated_at` on every table |
| Enums | Postgres enum types or a lookup table, not free-text strings |
| Access | app connects as a **least-privilege** role; migrations run as a separate owner role |
| Durability | automated **backups + a tested restore**; connection pooling (pgbouncer) under load |
| Geo | PostGIS geometry with **SRID 4326**, a **GiST** index, `ST_*` functions; GeoJSON in/out via `ST_GeomFromGeoJSON`/`ST_AsGeoJSON` |

## Per stack (your three)
- **Laravel** → Eloquent + migrations; `SoftDeletes` trait; `$fillable`/`$guarded` (mass-assignment = a security control); eager-load with `with()` to kill N+1; seeders + factories; `php artisan migrate --pretend` to preview.
- **FastAPI** → SQLModel/SQLAlchemy + **Alembic** migrations; sessions per request (dependency); `selectinload` to avoid N+1; Pydantic at the edge (app-validation), ORM models for storage.
- **Postgres/PostGIS** (both) → add the extension (`CREATE EXTENSION postgis`), geometry columns typed and SRID-set, GiST indexes, and simplify geometry server-side before shipping to the map (ties to `ux-maps`).

## Performance & safety quick hits
- Measure with `EXPLAIN ANALYZE` before optimizing; add the index the planner wants.
- Paginate with keyset (seek) for large tables, not huge `OFFSET`.
- Never `SELECT *` into an API; select the columns you return.
- Migrations: additive first (add column/table), backfill, then switch — so deploys don't break running code.

## Checklist
- [ ] Postgres (+PostGIS for geo); migrations versioned, reversible, in VCS
- [ ] Parameterized queries only; constraints in the DB; FKs and filter columns indexed; no N+1
- [ ] Soft-delete backs the undo UX; transactions on multi-step writes; idempotency keys on side effects
- [ ] Money decimal, time timestamptz UTC, created/updated on every table, public ids non-sequential
- [ ] App uses a least-privilege role; backups taken and a restore tested
- [ ] PostGIS: SRID 4326 + GiST index + ST_ functions; geometry simplified for the client
