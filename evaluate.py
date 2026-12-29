import csv, json
import faiss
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
    vec = model.encode([prefix + q["question"]], normalize_embeddings=True)
    _, ids = index.search(vec, K)
    hit = any(chunks[i]["file"] in files and chunks[i]["page"] in pages for i in ids[0])
    results.setdefault(q["type"], []).append(hit)
    print("HIT " if hit else "MISS", q["question"])

for kind, hits in results.items():
    print(f"{kind}: {sum(hits)}/{len(hits)}")
total = [h for hits in results.values() for h in hits]
print(f"hit rate@{K}: {sum(total)}/{len(total)}")
