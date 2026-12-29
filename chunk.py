import json, pathlib, sys
import pymupdf
from langchain_text_splitters import RecursiveCharacterTextSplitter

folder = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "reports")
splitter = RecursiveCharacterTextSplitter(chunk_size=1200, chunk_overlap=200)
count, spreads = 0, 0

with open("chunks.jsonl", "w", encoding="utf-8") as out:
    for pdf in sorted(folder.glob("*.pdf")):
        company, year = pdf.stem.split("_")
        for number, page in enumerate(pymupdf.open(pdf), start=1):
            r = page.rect
            if r.width > r.height * 1.2:   # two printed pages on one PDF page
                spreads += 1
                mid = (r.x0 + r.x1) / 2
                clips = [pymupdf.Rect(r.x0, r.y0, mid, r.y1),
                         pymupdf.Rect(mid, r.y0, r.x1, r.y1)]
            else:
                clips = [r]
            for clip in clips:
                for text in splitter.split_text(page.get_text(clip=clip, sort=True)):
                    out.write(json.dumps({"file": pdf.name, "company": company,
                                          "year": year, "page": number,
                                          "text": text}) + "\n")
                    count += 1
        print(pdf.name, "done")

print(count, "chunks,", spreads, "spread pages split")
