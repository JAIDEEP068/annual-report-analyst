import csv, sqlite3

con = sqlite3.connect("financials.db")
con.execute("DROP TABLE IF EXISTS financials")
con.execute("""CREATE TABLE financials(
    company TEXT, year TEXT, metric TEXT, value REAL, unit TEXT, page INTEGER,
    PRIMARY KEY (company, year, metric))""")

with open("financials.csv", encoding="utf-8-sig") as f:
    for n, line in enumerate(f, start=1):
        if line.strip() and line.count(",") != 5:
            print(n, line.strip())
            
with open("financials.csv", encoding="utf-8-sig") as f:
    rows = [(r["company"], r["year"], r["metric"],float(r["value"].replace(",", "")), r["unit"], int(r["page"]))
            for r in csv.DictReader(f)]

con.executemany("INSERT INTO financials VALUES (?,?,?,?,?,?)", rows)
con.commit()
print(len(rows), "rows loaded")

