from citescout.graph import graph

query = "Impact of LoRA on LLM fine-tuning cost"
final = {}

for update in graph.stream({"query": query}, stream_mode="updates"):
    for node_name, changes in update.items():
        print(f"--> finished: {node_name}")
        final.update(changes)

report = final["report"]
print("\n" + "=" * 60)
print(report.title)
print("=" * 60)
print(report.body_markdown)


# run from root- $env:PYTHONPATH="src"; python scripts/test_phase4.py