import pymupdf, json, pathlib

with open("pages.jsonl", "w", encoding="utf-8") as out:
    for pdf in pathlib.Path("reports").glob("*.pdf"):
        company, year = pdf.stem.split("_")
        for i, page in enumerate(pymupdf.open(pdf), start=1):
            row = {"company": company, "year": year, "page": i, "text": page.get_text()}
            out.write(json.dumps(row) + "\n")
            
rows = [json.loads(l) for l in open("pages.jsonl", encoding="utf-8")]
empty = [r for r in rows if len(r["text"].strip()) < 50]
print(len(rows), "pages,", len(empty), "nearly empty")
for r in empty[:20]:
    print(r["company"], r["year"], r["page"])            