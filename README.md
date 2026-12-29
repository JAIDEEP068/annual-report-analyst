# Annual Report Analyst

Ask questions about Infosys and TCS annual reports (FY24–FY26). Figures come from a database, explanations from report text. Runs locally.

## Architecture

```mermaid
flowchart LR
    Q[Question] --> A[LangChain agent<br/>qwen2.5:7b]
    A <--> M[MCP server]
    M --> F[get_financials] --> DB[(SQLite)]
    M --> C[calculate]
    M --> S[search_reports] --> R[Company/year filter<br/>FAISS + BM25<br/>reranker] --> P[(Report chunks)]
```

## Results

**End to end**

| Run | Score |
|---|---|
| Baseline (20 questions) | 14/20 |
| General tools (same 20) | 14/20 |
| Prompt rewrite (same 20) | 18/20 |
| New questions, agent unchanged | **12/15** |

The 18/20 is optimistic because the agent was tuned on those questions. The 15 new questions were written knowing how the agent works, so they are not fully blind. "Why" answers were graded by hand.

On the new questions: lookup 5/5, calculation 3/4, why 2/4, unanswerable 2/2.

**Retrieval (hit rate@5, 17 answerable questions)**

| Setup | Scoring | Hits |
|---|---|---|
| Dense | strict | 4/17 |
| Dense + company/year filter | strict | 5/17 |
| Hybrid + filter | strict | 6/17 |
| Hybrid + filter | relaxed | 9/17 |
| Hybrid + filter + reranker | relaxed | 10/17 |

Strict counts only the listed page. Relaxed also accepts, for lookups, the correct number elsewhere in the same report. Strict and relaxed rows are not directly comparable.

## Design choices
- **Figures in SQLite:** 48 values from consolidated statements, so numbers don't depend on text search.
- **Three general tools:** replaced one-tool-per-question-type.
- **Exact question to search:** the model had been rewriting the query and losing detail.
- **Restricted tools:** read-only database access; `calculate` accepts only basic arithmetic.

Operating profit = profit before exceptional items and tax + finance cost − other income.

## Setup

Needs Python 3.11 or 3.12 and [Ollama](https://ollama.com).

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install pymupdf langchain-text-splitters sentence-transformers faiss-cpu rank-bm25 "mcp<2" langchain langchain-ollama langchain-mcp-adapters streamlit gradio
ollama pull qwen2.5:7b
```

Download the six annual reports into `reports/` as `company_year.pdf` (for example `tcs_fy25.pdf`), then:

```powershell
.\.venv\Scripts\python.exe load_db.py
.\.venv\Scripts\python.exe chunk.py
.\.venv\Scripts\python.exe index.py
.\.venv\Scripts\python.exe agent.py
.\.venv\Scripts\python.exe run_eval.py
```

## Demo

Two interfaces over the same agent. Ollama must be running.

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py   # shows tool calls and pages searched
.\.venv\Scripts\python.exe app_gradio.py             # simple chat
```

Each question is answered on its own; follow-up questions don't carry context.

## Limitations
- Two companies, three years, eight metrics.
- Explanations are less reliable than figures; answers often lack page citations.
- The small model sometimes picks the wrong year, writes a wrong calculation or skips search.
- Two-column pages can be extracted with columns mixed.

See [failure_log.md](failure_log.md).
