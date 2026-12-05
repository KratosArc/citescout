from citescout.nodes.planner import planner
from citescout.nodes.searcher import searcher
from citescout.nodes.reader import reader
from citescout.nodes.summarizer import summarizer

state = {"query": "Impact of LoRA on LLM fine-tuning cost"}
for node in (planner, searcher, reader, summarizer):
    state.update(node(state))

print("\n=== RESULTS ===")
for s in state["sources"]:
    print(f"[{s.id}] relevant={s.relevant} full_text={s.full_text}")
    print(f"    {s.title}\n    {s.url}\n    {s.summary}\n")


# from root - $env:PYTHONPATH="src"; python scripts/test_phase3.py
