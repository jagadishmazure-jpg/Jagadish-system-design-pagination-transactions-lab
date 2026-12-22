"""Demo. By Aventure Cloud."""
from pagination_transactions_lab.core import *
rows = [{"ts": 1000 + i, "id": i} for i in range(20)]
p1, cur = cursor_page(rows, None, 5)
grown = [{"ts": 999, "id": 99}] + rows
print("offset page2 after insert:", [r["id"] for r in offset_page(grown, 2, 5)], "(duplicate 4)")
print("cursor page2 after insert:", [r["id"] for r in cursor_page(grown, cur, 5)[0]])
print("deep cost offset vs cursor:", offset_cost(1000, 20), cursor_cost(1000, 20))
s = AccountStore({"Asha": 50, "Ben": 20})
try: s.transfer("Asha", "Ben", 10, crash_after_debit=True)
except RuntimeError: print("crash rolled back:", s.balance("Asha"), s.balance("Ben"))
s.transfer("Asha", "Ben", 10); print("committed tip:", s.balance("Asha"), s.balance("Ben"), "log:", s.log)
