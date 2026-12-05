from ..config import settings
from ..llm import call_structured
from ..schemas import Plan
from ..state import AgentState


def planner(state: AgentState) -> dict:
    prompt = (
        f"You are a research planner. Break the query below into at most "
        f"{settings.max_sub_questions} specific, searchable sub-questions "
        f"that together cover it. No overlap between them.\n\n"
        f"Query: {state['query']}"
    )
    plan = call_structured(prompt, Plan)
    return {"sub_questions": plan.sub_questions}