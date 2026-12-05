import argparse
import json
import time
from pathlib import Path

from citescout.config import settings
from citescout.graph import graph
from citescout.tracking import totals

EVAL_DIR = Path(__file__).parent
QUERIES = EVAL_DIR / "queries.json"
RESULTS = EVAL_DIR / "results.jsonl"
REPORTS = EVAL_DIR / "reports"


def load_done() -> set[str]:
    if not RESULTS.exists():
        return set()
    lines = RESULTS.read_text(encoding="utf-8").splitlines()
    return {json.loads(l)["id"] for l in lines if l.strip()}


def run_one(q: dict) -> dict:
    before, start = totals(), time.time()
    state = graph.invoke({"query": q["query"]})
    after = totals()
    if state.get("verifier_error"):
        raise RuntimeError(f"verifier failed: {state['verifier_error']}")

    report = state["report"]
    claims = report.claims
    REPORTS.mkdir(exist_ok=True)
    (REPORTS / f"{q['id']}.md").write_text(
        f"# {report.title}\n\n{report.body_markdown}", encoding="utf-8"
    )
    return {
        "id": q["id"],
        "query": q["query"],
        "model": settings.llm_model,
        "sources_total": len(state["sources"]),
        "sources_cited": len(report.sources),
        "claims": len(claims),
        "supported": sum(c.verified is True for c in claims),
        "unsupported": sum(c.verified is False for c in claims),
        "unverifiable": sum(c.verified is None for c in claims),
        "loops": state.get("loop_count", 0),
        "llm_calls": after["llm_calls"] - before["llm_calls"],
        "input_tokens": after["input_tokens"] - before["input_tokens"],
        "output_tokens": after["output_tokens"] - before["output_tokens"],
        "seconds": round(time.time() - start, 1),
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--max", type=int, default=3, help="max queries to run now")
    args = ap.parse_args()

    queries = json.loads(QUERIES.read_text(encoding="utf-8"))
    done = load_done()
    todo = [q for q in queries if q["id"] not in done][: args.max]
    print(f"{len(done)}/{len(queries)} done. Running {len(todo)} now.")

    for q in todo:
        print(f"\n=== {q['id']}: {q['query']}")
        try:
            row = run_one(q)
        except Exception as e:
            msg = str(e)
            if "PerDay" in msg or "per day" in msg:
                print("Daily quota exhausted. Stopping; rerun tomorrow.")
                break
            print(f"[eval] {q['id']} failed, will retry next run: {msg[:200]}")
            continue
        with RESULTS.open("a", encoding="utf-8") as f:
            f.write(json.dumps(row) + "\n")
        print(
            f"[eval] {q['id']} ok: claims={row['claims']} supported={row['supported']} "
            f"unsupported={row['unsupported']} unverifiable={row['unverifiable']}"
        )


if __name__ == "__main__":
    main()


# from root - $env:PYTHONPATH="src"; python eval/run_eval.py --max 3
# from root - $env:PYTHONPATH="src"; python eval/summarize.py
# run till 12 queries not completed

