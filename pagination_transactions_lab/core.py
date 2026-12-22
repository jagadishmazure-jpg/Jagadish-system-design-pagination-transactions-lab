"""Core simulation: offset vs cursor paging, ACID transfer store.

By Aventure Cloud. Standard library only. Models the guarantees; it is not a
database engine.
"""
from __future__ import annotations
import base64, json, threading

__all__ = ["offset_page", "cursor_page", "encode_cursor", "decode_cursor",
           "offset_cost", "cursor_cost", "AccountStore", "TransferRejected"]

class TransferRejected(ValueError):
    """Raised when a transfer breaks a consistency rule."""

def _sorted(rows):
    return sorted(rows, key=lambda r: (r["ts"], r["id"]))

def offset_page(rows, page, size):
    if page < 1 or size < 1:
        raise ValueError("page and size must be positive")
    ordered = _sorted(rows)
    start = (page - 1) * size
    return ordered[start:start + size]

def encode_cursor(row):
    raw = json.dumps([row["ts"], row["id"]]).encode()
    return base64.urlsafe_b64encode(raw).decode()

def decode_cursor(cursor):
    ts, rid = json.loads(base64.urlsafe_b64decode(cursor.encode()))
    return (ts, rid)

def cursor_page(rows, cursor, size):
    """Rows strictly after the bookmark. Returns (page, next_cursor_or_None)."""
    if size < 1:
        raise ValueError("size must be positive")
    ordered = _sorted(rows)
    if cursor is not None:
        mark = decode_cursor(cursor)
        ordered = [r for r in ordered if (r["ts"], r["id"]) > mark]
    page = ordered[:size]
    nxt = encode_cursor(page[-1]) if len(ordered) > size and page else None
    return page, nxt

def offset_cost(page, size):
    """Rows touched: the database walks skipped rows plus the page."""
    return (page - 1) * size + size

def cursor_cost(page, size):
    """Rows touched with an indexed seek: about one page, any depth."""
    return size

class AccountStore:
    """ACID transfer model: atomic rollback, balance rule, lock isolation,
    append-only log replayed for durability."""
    def __init__(self, balances):
        self._balances = dict(balances)
        self._lock = threading.Lock()
        self.log = []          # durable record of committed transfers
        self._seen_keys = set()

    def balance(self, name):
        return self._balances[name]

    def total(self):
        return sum(self._balances.values())

    def transfer(self, src, dst, amount, idempotency_key=None, crash_after_debit=False):
        with self._lock:  # isolation: one transfer at a time, no half-seen state
            if idempotency_key is not None and idempotency_key in self._seen_keys:
                return "duplicate-ignored"
            if amount <= 0:
                raise TransferRejected("amount must be positive")
            if src not in self._balances or dst not in self._balances:
                raise TransferRejected("unknown account")
            if self._balances[src] - amount < 0:
                raise TransferRejected("balance would go below zero")
            snapshot = dict(self._balances)
            try:
                self._balances[src] -= amount
                if crash_after_debit:
                    raise RuntimeError("simulated crash before credit")
                self._balances[dst] += amount
            except RuntimeError:
                self._balances = snapshot  # atomicity: rollback
                raise
            # durability: log first, then report success
            self.log.append((src, dst, amount))
            if idempotency_key is not None:
                self._seen_keys.add(idempotency_key)
            return "committed"

    @classmethod
    def replay(cls, opening, log):
        """Rebuild balances from the durable log after a restart."""
        store = cls(opening)
        for src, dst, amount in log:
            store._balances[src] -= amount
            store._balances[dst] += amount
            store.log.append((src, dst, amount))
        return store
