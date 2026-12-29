import csv, json, re
import faiss
from rank_bm25 import BM25Okapi
from sentence_transformers import SentenceTransformer
from sentence_transformers import CrossEncoder
reranker = CrossEncoder("cross-encoder/ms-marco-MiniLM-L-6-v2")

K = 5
chunks = [json.loads(l) for l in open("chunks.jsonl", encoding="utf-8")]
index = faiss.read_index("index.faiss")
model = SentenceTransformer("BAAI/bge-small-en-v1.5")
prefix = "Represent this sentence for searching relevant passages: "

def tokens(s):
    return re.findall(r"[a-z0-9]+", s.lower())

bm25 = BM25Okapi([tokens(c["text"]) for c in chunks])

def search(question):
    vec = model.encode([prefix + question], normalize_embeddings=True)
    _, dense = index.search(vec, index.ntotal)
    scores = bm25.get_scores(tokens(question))
    sparse = sorted(range(len(chunks)), key=lambda i: -scores[i])

    fused = {}                       # reciprocal rank fusion
    for ranking in (dense[0], sparse):
        for rank, i in enumerate(ranking):
            fused[int(i)] = fused.get(int(i), 0) + 1 / (60 + rank)
    ranked = sorted(fused, key=fused.get, reverse=True)

    companies = [c for c in ("infosys", "tcs") if c in question.lower()] or ["infosys", "tcs"]
    years = ["fy" + y for y in re.findall(r"FY(\d\d)", question)]
    ids = []
    for c in companies:
        match = [i for i in ranked if chunks[i]["company"] == c and (not years or chunks[i]["year"] in years)]
        top = match[:30]
        scores = reranker.predict ([(question, f"{chunks[i]['company']} {chunks[i]['year']}\n{chunks[i]['text']}") for i in top])
        best = sorted(zip(scores, top), reverse=True)
        ids += [i for _, i in best[:K // len(companies)]]
    return ids

def is_hit(i, q, files, pages):
    c = chunks[i]
    if c["file"] not in files:
        return False
    if c["page"] in pages:
        return True
    # lookups: the right number on another page of the same report also counts
    return q["type"] == "lookup" and q["answer"] in c["text"].replace(",", "")

results = {}
for q in csv.DictReader(open("eval.csv", encoding="utf-8-sig")):
    if q["type"] == "unanswerable":
        continue
    files = q["source_file"].split(";")
    pages = {int(p) for p in q["page"].split(";")}
    hit = any(is_hit(i, q, files, pages) for i in search(q["question"]))   
    results.setdefault(q["type"], []).append(hit)
    print("HIT " if hit else "MISS", q["question"])

for kind, hits in results.items():
    print(f"{kind}: {sum(hits)}/{len(hits)}")
total = [h for hits in results.values() for h in hits]
print(f"hit rate@{K}: {sum(total)}/{len(total)}")