from langchain_ollama import ChatOllama
from retriever import search, chunks

llm = ChatOllama(model="llama3.2:3b", temperature=0, num_ctx=8192)

while question := input("\nQuestion: ").strip():
    ids = search(question)
    context = "\n\n".join(
                f"[{chunks[i]['file']} p{chunks[i]['page']}]\n{chunks[i]['text'].replace('`', '₹')}"
        for i in ids)
    prompt = f"""Answer using only the context.
If the answer isn't in the context, reply exactly: not found

Context:
{context}

Question: {question}"""
    reply = llm.invoke(prompt).content
    print(reply)
    if "not found" not in reply.lower():
        pages = sorted({(chunks[i]["file"], chunks[i]["page"]) for i in ids})
        print("Retrieved from:", ", ".join(f"{f} p{p}" for f, p in pages))
