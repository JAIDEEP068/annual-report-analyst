import csv, json
import faiss
import re
from sentence_transformers import SentenceTransformer

K = 5
chunks = [json.loads(l) for l in open("chunks.jsonl", encoding="utf-8")]
index = faiss.read_index("index.faiss")
model = SentenceTransformer("BAAI/bge-small-en-v1.5")
prefix = "Represent this sentence for searching relevant passages: "

results = {}
for q in csv.DictReader(open("eval.csv", encoding="utf-8-sig")):
    if q["type"] == "unanswerable":
        continue
    files = q["source_file"].split(";")
    pages = {int(p) for p in q["page"].split(";")}
    text = q["question"]
    vec = model.encode([prefix + text], normalize_embeddings=True)
    _, ranked = index.search(vec, index.ntotal)   # all chunks, best first

    companies = [c for c in ("infosys", "tcs") if c in text.lower()] or ["infosys", "tcs"]
    years = ["fy" + y for y in re.findall(r"FY(\d\d)", text)]

    ids = []
    for c in companies:
        match = [i for i in ranked[0] if chunks[i]["company"] == c and (not years or chunks[i]["year"] in years)]
        ids += match[:K // len(companies)]

    hit = any(chunks[i]["file"] in files and chunks[i]["page"] in pages for i in ids)
    results.setdefault(q["type"], []).append(hit)
    print("HIT " if hit else "MISS", q["question"])

for kind, hits in results.items():
    print(f"{kind}: {sum(hits)}/{len(hits)}")
total = [h for hits in results.values() for h in hits]
print(f"hit rate@{K}: {sum(total)}/{len(total)}")
