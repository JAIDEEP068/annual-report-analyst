import json
import faiss
from sentence_transformers import SentenceTransformer

chunks = [json.loads(l) for l in open("chunks.jsonl", encoding="utf-8")]
model = SentenceTransformer("BAAI/bge-small-en-v1.5")
texts = [f"{c['company']} {c['year']}\n{c['text']}" for c in chunks]
vectors = model.encode(texts, normalize_embeddings=True, show_progress_bar=True)

index = faiss.IndexFlatIP(vectors.shape[1])
index.add(vectors)
faiss.write_index(index, "index.faiss")
print(index.ntotal, "vectors saved")
