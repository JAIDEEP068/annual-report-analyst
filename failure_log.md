# Failure log

| # | Stage | What went wrong | Cause | Fix | Status |
|---|---|---|---|---|---|
| 1 | Data | 9 Infosys and 2 TCS values in financials.csv were wrong; a comma inside a number also broke loading | Manual entry | Checked against consolidated statements; removed commas | Fixed |
| 2 | Retrieval | Dense search hit only 4/17 (hit rate@5) | Likely confusion between similar reports and weak exact-term matching | Company/year filter, BM25 hybrid, reranker: 10/17 (relaxed scoring) | Improved |
| 3 | Evaluation | Correct figures on other pages were marked as misses | One page listed per question | Relaxed scoring for lookups, reported separately | Fixed |
| 4 | Generation | llama3.2:3b gave no citations | Model ignored the instruction | Code prints the retrieved pages | Partly fixed |
| 5 | Extraction | Rupee symbol appeared as a backtick | Likely the PDF font mapping | Replaced in answer.py only | Partly fixed |
| 6 | Extraction | Two-column text is interleaved (TCS FY26 p59) | sort=True in chunk.py | Not yet tested | Open |
| 7 | Agent | Hit the recursion limit of 12 | Not confirmed | Stream each step | Did not recur |
| 8 | Agent | Reported 10.6% revenue growth (actual 9.6%) | SQL join had no metric filter | Typed tool, later replaced (row 13) | Fixed |
| 9 | Agent | Net profit query returned no rows | Searched 'net profit' instead of 'net_profit' | Typed metric values | Fixed |
| 10 | Agent | Guessed nonexistent columns, then searched repeatedly | Model did not know the schema | Typed tool, later replaced (row 13) | Fixed |
| 11 | Agent | Answered "not found" for an answerable question | Model rewrote the search query | Code passes the question unchanged | Fixed for this question |
| 12 | Agent | Answers lack page citations | Small model not following instructions | Code lists the pages searched | Partly fixed |
| 13 | Design | One tool per question type only covered questions already seen | Patching failures one at a time | get_financials, calculate, search_reports | Fixed |
| 14 | Agent | 3 unanswerable questions did not return "not found": one tried to forecast FY28, two declined in other words | Possibly the "always call a tool" instruction | Rewrote the system prompt | Fixed: 3/3 original, 2/2 new |
| 15 | Agent | Wrote "Let's calculate..." and stopped | Model narrating instead of calling the tool | Prompt: call tools without describing | Did not recur |
| 16 | Agent | TCS net margin given as 1.85% (actual 18.5%) | Likely a wrong expression | None yet | Open |
| 17 | Agent | TCS employee cost growth given as 10.61% (actual 6.3%) | Used FY24 as base year instead of FY25 | None yet | Open |
| 18 | Agent | "not found" without searching (exceptional items; Labour Codes) | Model skipped the tool | None yet | Open |
| 19 | Generation | Wrong main reason for Infosys FY25 revenue growth | Not confirmed | None yet | Open |
| 20 | Evaluation | Script passed an answer whose final figure was wrong | Grader accepts the right number anywhere in the reply | Read replies by hand | Open |

Scores: 14/20 baseline, 14/20 after general tools, 18/20 after prompt change (same 20 questions), 12/15 on new questions.
