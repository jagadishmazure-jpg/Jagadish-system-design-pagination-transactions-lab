import threading
import pytest
from pagination_transactions_lab.core import *

ROWS = [{"ts": 1000 + i, "id": i} for i in range(50)]

def test_offset_first_page():
    assert [r["id"] for r in offset_page(ROWS, 1, 5)] == [0, 1, 2, 3, 4]
def test_offset_deep_page():
    assert [r["id"] for r in offset_page(ROWS, 10, 5)] == [45, 46, 47, 48, 49]
def test_offset_invalid_rejected():
    with pytest.raises(ValueError): offset_page(ROWS, 0, 5)
def test_offset_duplicates_after_insert():
    p1 = offset_page(ROWS, 1, 5)
    grown = [{"ts": 999, "id": 99}] + ROWS
    p2 = offset_page(grown, 2, 5)
    assert {r["id"] for r in p1} & {r["id"] for r in p2}  # duplicate exists
def test_cursor_no_duplicates_after_insert():
    p1, cur = cursor_page(ROWS, None, 5)
    grown = [{"ts": 999, "id": 99}] + ROWS
    p2, _ = cursor_page(grown, cur, 5)
    assert not ({r["id"] for r in p1} & {r["id"] for r in p2})
    assert [r["id"] for r in p2] == [5, 6, 7, 8, 9]
def test_cursor_walks_all_without_gaps():
    seen, cur = [], None
    while True:
        page, cur = cursor_page(ROWS, cur, 7)
        seen += [r["id"] for r in page]
        if cur is None: break
    assert seen == list(range(50))
def test_cursor_roundtrip():
    assert decode_cursor(encode_cursor({"ts": 1004, "id": 4})) == (1004, 4)
def test_cursor_tie_breaker_by_id():
    rows = [{"ts": 1000, "id": i} for i in range(6)]
    p1, cur = cursor_page(rows, None, 3); p2, _ = cursor_page(rows, cur, 3)
    assert [r["id"] for r in p1 + p2] == list(range(6))
def test_deep_cost_offset_vs_cursor():
    assert offset_cost(1000, 20) == 20000 and cursor_cost(1000, 20) == 20
def test_skip_980_cost():
    assert offset_cost(50, 20) == 1000  # skip 980, take 20, touch 1000
def test_transfer_commits():
    s = AccountStore({"Asha": 50, "Ben": 20}); s.transfer("Asha", "Ben", 10)
    assert (s.balance("Asha"), s.balance("Ben"), s.total()) == (40, 30, 70)
def test_crash_rolls_back():
    s = AccountStore({"Asha": 50, "Ben": 20})
    with pytest.raises(RuntimeError): s.transfer("Asha", "Ben", 10, crash_after_debit=True)
    assert (s.balance("Asha"), s.balance("Ben")) == (50, 20) and s.log == []
def test_overdraft_rejected():
    s = AccountStore({"Asha": 5, "Ben": 20})
    with pytest.raises(TransferRejected): s.transfer("Asha", "Ben", 10)
    assert s.balance("Asha") == 5
def test_negative_amount_rejected():
    s = AccountStore({"Asha": 50, "Ben": 20})
    with pytest.raises(TransferRejected): s.transfer("Asha", "Ben", -10)
def test_unknown_account_rejected():
    s = AccountStore({"Asha": 50})
    with pytest.raises(TransferRejected): s.transfer("Asha", "Ghost", 1)
def test_idempotent_retry_applies_once():
    s = AccountStore({"Asha": 50, "Ben": 20})
    assert s.transfer("Asha", "Ben", 10, idempotency_key="k1") == "committed"
    assert s.transfer("Asha", "Ben", 10, idempotency_key="k1") == "duplicate-ignored"
    assert s.balance("Ben") == 30
def test_durability_replay():
    s = AccountStore({"Asha": 50, "Ben": 20}); s.transfer("Asha", "Ben", 10)
    restored = AccountStore.replay({"Asha": 50, "Ben": 20}, s.log)
    assert (restored.balance("Asha"), restored.balance("Ben")) == (40, 30)
def test_concurrent_transfers_conserve_total():
    s = AccountStore({"Asha": 1000, "Ben": 0})
    threads = [threading.Thread(target=s.transfer, args=("Asha", "Ben", 10)) for _ in range(20)]
    [t.start() for t in threads]; [t.join() for t in threads]
    assert s.total() == 1000 and s.balance("Ben") == 200
def test_concurrent_overdraft_never_negative():
    s = AccountStore({"Asha": 50, "Ben": 0})
    def attempt():
        try: s.transfer("Asha", "Ben", 10)
        except TransferRejected: pass
    threads = [threading.Thread(target=attempt) for _ in range(20)]
    [t.start() for t in threads]; [t.join() for t in threads]
    assert s.balance("Asha") >= 0 and s.total() == 50
def test_cursor_empty():
    assert cursor_page([], None, 5) == ([], None)
