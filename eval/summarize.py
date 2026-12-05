import json
from pathlib import Path

EVAL_DIR = Path(__file__).parent
lines = (EVAL_DIR / "results.jsonl").read_text(encoding="utf-8").splitlines()
rows = [json.loads(l) for l in lines if l.strip()]

out = [
    "| id | claims | supported | unsupported | unverifiable | cited src | loops | LLM calls | tokens in/out | sec |",
    "|---|---|---|---|---|---|---|---|---|---|",
]
for r in rows:
    out.append(
        f"| {r['id']} | {r['claims']} | {r['supported']} | {r['unsupported']} | "
        f"{r['unverifiable']} | {r['sources_cited']} | {r['loops']} | {r['llm_calls']} | "
        f"{r['input_tokens']}/{r['output_tokens']} | {r['seconds']} |"
    )

sup = sum(r["supported"] for r in rows)
uns = sum(r["unsupported"] for r in rows)
unv = sum(r["unverifiable"] for r in rows)
checked = sup + uns
rate = f"{100 * sup / checked:.0f}%" if checked else "n/a"

out += [
    "",
    f"**Queries run:** {len(rows)}",
    f"**Claims:** {sup + uns + unv} total, {sup} supported, {uns} unsupported, {unv} unverifiable",
    f"**Verifier-supported rate:** {rate} (of claims the verifier could check)",
    f"**Avg LLM calls per query:** {sum(r['llm_calls'] for r in rows) / len(rows):.1f}",
    f"**Models:** {', '.join(sorted({r['model'] for r in rows}))}",
]
(EVAL_DIR / "results.md").write_text("\n".join(out), encoding="utf-8")
print("\n".join(out))

# from root - $env:PYTHONPATH="src"; python eval/run_eval.py --max 3
# from root - $env:PYTHONPATH="src"; python eval/summarize.py