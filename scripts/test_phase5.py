from citescout.graph import graph
from citescout.config import settings
from citescout.tracking import totals

final = {}
for update in graph.stream(
    {"query": "Impact of LoRA on LLM fine-tuning cost"}, stream_mode="updates"
):
    for node, changes in update.items():
        print(f"--> finished: {node}")
        final.update(changes)

report = final["report"]
print("\nCLAIM CHECK")
for i, c in enumerate(report.claims, 1):
    mark = {True: "OK ", False: "BAD", None: "n/a"}[c.verified]
    print(f"{i}. [{mark}] {c.text[:90]}  cited={c.source_ids}")


t = totals()
cost = (t["input_tokens"] * settings.price_in_per_m + t["output_tokens"] * settings.price_out_per_m) / 1_000_000
print(f"\nUSAGE: {t}  est_cost=${cost:.4f}")



body = report.body_markdown
if "## Verification notes" in body:
    print("\n" + body[body.index("## Verification notes"):])



# from root run: $env:PYTHONPATH="src"; python scripts/test_phase5.py