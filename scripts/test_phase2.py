# always run from root - $env:PYTHONPATH="src"; python scripts/test_phase2.py

from citescout.nodes.planner import planner
from citescout.nodes.searcher import searcher


state = {"query": "Impact of LoRA on LLM fine-tuning cost "}

state.update(planner(state))
print("SUB_QUESTIONS:")
for q in state["sub_questions"]:
    print("-", q)

state.update(searcher(state))
print(f"\nSOURCES ({len(state['sources'])}):")
for s in state["sources"]:
    print(f"[{s.id}] {s.title}\n     {s.url}\n     {s.content[:120]}...\n")    