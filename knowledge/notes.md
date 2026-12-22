# Knowledge Notes — Pagination and Transactions

By Aventure Cloud

- Offset: skip 980 take 20 walks skipped rows; deep pages crawl; inserts shift positions and duplicate rows.
- Cursor: bookmark of timestamp plus id, indexed seek, page 1000 as fast as page 1, inserts before bookmark are safe.
- Sort must be stable with a unique tie-breaker; cursors are opaque and versioned.
- ACID: atomicity (all or nothing, rollback), consistency (balance rule), isolation (no half-seen work), durability (log to disk before commit acknowledgement).
- The $10 tip: debit and credit are one transaction or money vanishes on crash.
- Idempotency keys make retries apply exactly once; keep transactions short.
- Azure-first shape: Front Door and API Management at the edge, Azure SQL or PostgreSQL for data.
