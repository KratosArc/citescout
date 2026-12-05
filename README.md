# CiteScout 🔎

![CI](https://github.com/KratosArc/citescout/actions/workflows/ci.yml/badge.svg)

An autonomous research agent. Give it a question and it plans sub-questions, searches the web, reads the pages, critiques its own coverage, writes a **citation-backed report**, and then **verifies each key claim against the text of the sources it cited**.

**Live demo:** https://YOUR-SERVICE.onrender.com *(free tier: the first load after idle can take about a minute, and the sidebar has a "View sample report" button that needs no API call)*

## Why this exists

Manual research means opening dozens of tabs, skimming, and copy-pasting links. LLM answers are fast but often cite sources that do not actually say what is claimed. CiteScout keeps the speed and adds a check: every claim in the report is tested against the cited source text, and the ones it cannot confirm are flagged instead of hidden.

## How it works

```mermaid
flowchart LR
    Q[Query] --> P[Planner]
    P --> S[Searcher]
    S --> R[Reader]
    R --> M[Summarizer]
    M --> C{Critic}
    C -- gaps found --> S
    C -- sufficient --> W[Writer]
    W --> V[Verifier]
    V --> O[Report + claim check]
```

| Step | What it does |
|---|---|
| **Planner** | Breaks the query into a few short, searchable sub-questions |
| **Searcher** | Runs Tavily searches, removes duplicate URLs, numbers each source for citations |
| **Reader** | Fetches full page text (httpx + trafilatura, truncated to 6000 chars). Falls back to the search snippet if a page blocks the fetch or is a PDF |
| **Summarizer** | Summarizes all sources in one batched LLM call and marks each as relevant or not |
| **Critic** | Decides if the evidence is enough. If not, creates follow-up queries and loops back (capped by `MAX_SEARCH_LOOPS`) |
| **Writer** | Writes the report using only relevant summaries, with `[n]` citations. The sources list is built by code, and citations to non-existent sources are flagged |
| **Verifier** | Checks each claim the writer listed against the full text of its cited sources. Result is supported, unsupported, or unverifiable (when only a snippet was available) |

The orchestration is a [LangGraph](https://github.com/langchain-ai/langgraph) state graph with a conditional edge for the critic loop.

## Evaluation

12 queries (AI/ML topics plus a few outside the domain), run on `gemini-3.6-flash`, 5 LLM calls per query on average.

| Metric | Result |
|---|---|
| Claims checked | 99 |
| Supported | 78 |
| Unsupported | 14 |
| Unverifiable (snippet-only source) | 7 |
| Supported rate (of claims the verifier could check) | 85% (78 of 92) |

Full per-query table: [`eval/results.md`](eval/results.md). Generated reports: [`eval/reports/`](eval/reports/).

<!-- TODO: after reviewing flagged claims by hand, add one line here, e.g. "I manually checked N flagged claims: X were writer errors, Y were verifier errors." -->

**How to read these numbers**

- "Supported" means the claim was found in the cited source text. It is a measure of **faithfulness to the cited text**, not of factual accuracy.
- The verifier is an LLM from the same model family as the writer, and it reads source text truncated to 6000 characters, so it can miss claims (false negatives) and can also approve wrong ones.
- The verifier checks the claims the writer lists, not every sentence of the report.
- It does not rate how reliable a source is. A claim backed by a weak blog can still be "supported".

## Tech stack

| Layer | Tools |
|---|---|
| Orchestration | LangGraph |
| LLM | Gemini by default; Groq and OpenAI supported through `LLM_PROVIDER` |
| Search and extraction | Tavily, httpx, trafilatura |
| Data validation | Pydantic (typed LLM outputs and graph state) |
| UI | Streamlit (live progress, claim check, report download) |
| Quality | pytest with mocked LLM and search, GitHub Actions CI |
| Delivery | Docker, Render |

## Project structure

```
citescout/
├── app/streamlit_app.py       # Streamlit UI
├── src/citescout/
│   ├── config.py              # settings from .env
│   ├── schemas.py             # Pydantic models
│   ├── state.py               # LangGraph state
│   ├── llm.py                 # LLM factory + retry
│   ├── tracking.py            # LLM call and token counter
│   ├── graph.py               # nodes + edges + critic loop
│   ├── nodes/                 # planner, searcher, reader, summarizer, critic, writer, verifier
│   └── tools/                 # search.py (Tavily), extract.py (page text)
├── tests/                     # pytest, no API keys needed
├── eval/                      # queries, resumable runner, results, reports
├── Dockerfile
├── render.yaml                # Render blueprint
└── .github/workflows/ci.yml   # tests + docker build
```

## Run locally

Requires Python 3.12+ and API keys for [Google AI Studio](https://aistudio.google.com) (Gemini) and [Tavily](https://tavily.com), both have free tiers.

```bash
git clone https://github.com/KratosArc/citescout.git
cd citescout
python -m venv .venv
# Windows: .venv\Scripts\activate    macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

Create a `.env` file in the project root:

```
LLM_PROVIDER=gemini
LLM_MODEL=gemini-3.6-flash
GOOGLE_API_KEY=your_key
TAVILY_API_KEY=your_key
```

Model names change over time, so check your provider's current list if you get a "model not found" error.

```bash
streamlit run app/streamlit_app.py
```

## Run with Docker

```bash
docker build -t citescout .
docker run --rm -p 8501:8501 --env-file .env citescout
```

Then open `http://localhost:8501`. Keys are passed at run time and are not baked into the image.

## Tests and evaluation

```bash
pytest -q
```

Tests mock the LLM and search, so they run offline and use no API quota. One test is marked `xfail` on purpose: it documents that URL normalization (treating `site.com/a`, `site.com/a/` and `site.com/a?utm=x` as the same page) is not implemented yet.

```bash
# Linux/macOS: PYTHONPATH=src python eval/run_eval.py --max 3
# Windows PowerShell:
$env:PYTHONPATH="src"; python eval/run_eval.py --max 3
python eval/summarize.py
```

The eval runner is resumable: it skips finished queries, stops cleanly when a daily API quota runs out, and does not save a query if the verifier failed.

## Deploy

`render.yaml` defines a Docker web service for [Render](https://render.com). Create a Blueprint from this repo and set `GOOGLE_API_KEY` and `TAVILY_API_KEY` in the dashboard. On Render's free plan the service sleeps after a period of inactivity.

## Known limitations

- PDFs and pages that block scraping fall back to the short search snippet, so claims from them are marked unverifiable.
- Source text is truncated to 6000 characters, so evidence later in a long page can be missed.
- URL normalization is not implemented yet (see the `xfail` test).
- The verifier shares a model family with the writer and does not score source reliability.
- On a free API tier, daily quotas limit how many reports can be generated.

## Ideas for next steps

- Auto-repair: have the writer remove or fix claims the verifier flags, then re-run the eval and compare rates.
- Score source quality (paper, official docs, vendor blog) and show it next to each citation.
- Verify every cited sentence in the report, not only the listed claims.
- Use a different model family as the judge to reduce self-preference bias.

## Author

Built by [KratosArc](https://github.com/KratosArc).