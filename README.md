# System Design Pagination and Transactions Lab

**By Aventure Cloud**

Standard-library simulation for System Design Part 2, Part 4 (Concepts 7-8),
using the fictional NorthHarvest Retail Group. Learners learn from our
Confluence and portfolio projects, with trainers teaching basic to experience
level.

## What it models

- Offset pagination: skip-980 deep cost and duplicates after front inserts.
- Cursor pagination: timestamp-plus-id bookmark, no duplicates, page 1000 at
  page-1 cost.
- ACID transfer: atomic rollback on crash, balance consistency rule, lock
  isolation under concurrency, durability by log replay, idempotent retries.

## Run

```bash
python3 demo.py
python3 eval_gate.py
python3 -m pytest -q
```

## Limits

This is a teaching simulation, not a database engine. No network, no cloud
resources, no external dependencies. Verified locally: 20 tests passing, demo runs, eval gate PASS.
