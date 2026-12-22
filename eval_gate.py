"""Eval gate: PASS only if bypass attempts are rejected. By Aventure Cloud."""
import sys
from pagination_transactions_lab.core import *
rows = [{"ts": 1000 + i, "id": i} for i in range(20)]
p1, cur = cursor_page(rows, None, 5)
grown = [{"ts": 999, "id": 99}] + rows
p2, _ = cursor_page(grown, cur, 5)
checks = [("cursor no duplicates", not ({r["id"] for r in p1} & {r["id"] for r in p2})),
          ("deep cursor cheap", cursor_cost(1000, 20) == 20 < offset_cost(1000, 20))]
s = AccountStore({"Asha": 50, "Ben": 20})
try:
    s.transfer("Asha", "Ben", 999); checks.append(("overdraft rejected", False))
except TransferRejected:
    checks.append(("overdraft rejected", s.balance("Asha") == 50))
try:
    s.transfer("Asha", "Ben", -5); checks.append(("negative rejected", False))
except TransferRejected:
    checks.append(("negative rejected", True))
try:
    s.transfer("Asha", "Ben", 10, crash_after_debit=True); checks.append(("crash rollback", False))
except RuntimeError:
    checks.append(("crash rollback", (s.balance("Asha"), s.balance("Ben")) == (50, 20)))
for name, ok in checks: print(("PASS" if ok else "FAIL"), name)
print("PASS" if all(ok for _, ok in checks) else "FAIL")
sys.exit(0 if all(ok for _, ok in checks) else 1)
