import csv

metrics = ["revenue", "operating_profit", "net_profit", "employee_cost","total_assets", "equity", "operating_cash_flow", "headcount"]

with open("financials.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["company", "year", "metric", "value", "unit", "page"])
    for c in ["infosys", "tcs"]:
        for y in ["fy24", "fy25", "fy26"]:
            for m in metrics:
                w.writerow([c, y, m, "", "count" if m == "headcount" else "crore", ""])