import sqlite3

con = sqlite3.connect("financials.db")
data = {}
for c, y, m, v in con.execute("SELECT company, year, metric, value FROM financials"):
    data.setdefault((c, y), {})[m] = v

for (c, y), d in sorted(data.items()):
    margin = d["net_profit"] / d["revenue"] * 100
    op = d["operating_profit"] / d["revenue"] * 100
    print(f"{c} {y}: op margin {op:.1f}%, net margin {margin:.1f}%, "f"equity/assets {d['equity'] / d['total_assets']:.2f}, "
          f"revenue per employee {d['revenue'] * 100 / d['headcount']:.1f} lakh")