import asyncio, csv, re, time
from agent import ask, build_agent, sources

def grade(kind, expected, reply):
    if kind == "unanswerable":
        return "pass" if "not found" in reply.lower() else "fail"
    try:
        target = float(expected)
    except ValueError:
        return "check"      # text answers: grade by hand
    numbers = re.findall(r"\d+(?:\.\d+)?", reply.replace(",", ""))
    return "pass" if any(abs(float(n) - target) < 0.05 for n in numbers) else "fail"

async def main():
    agent = await build_agent()
    rows = list(csv.DictReader(open("eval_unseen.csv", encoding="utf-8-sig")))
    with open("results_unseen.csv", "w", newline="", encoding="utf-8-sig") as f:
        out = csv.writer(f)
        out.writerow(["type", "question", "expected", "reply", "tools",
                      "retrieved", "seconds", "grade"])
        for n, q in enumerate(rows, start=1):
            start = time.time()
            try:
                messages = await ask(agent, q["question"])
                reply = messages[-1].content
                used = " ".join(c["name"] for m in messages
                                for c in getattr(m, "tool_calls", []))
                found = sources(messages)
                mark = grade(q["type"], q["answer"], reply)
            except Exception as e:
                reply, used, found, mark = f"{type(e).__name__}: {e}", "", "", "fail"
            out.writerow([q["type"], q["question"], q["answer"], reply, used,
                          found, round(time.time() - start), mark])
            f.flush()
            print(f"{n}/{len(rows)} {mark}: {q['question']}")

asyncio.run(main())
