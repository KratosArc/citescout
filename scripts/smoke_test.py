from citescout.llm import call_structured
from citescout.schemas import Plan

plan = call_structured(
    "Break this research query into 3 searchable sub-questions: "
    "'Impact of LoRA on LLM fine-tuning cost'",
    Plan,
)
print(type(plan))
for i, q in enumerate(plan.sub_questions, 1):
    print(i, q)

# $env:PYTHONPATH="src"; python scripts/smoke_test.py - to run smoke test of phase 1 from root 

