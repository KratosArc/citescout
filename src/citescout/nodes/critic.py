from ..config import settings
from ..llm import call_structured
from ..schemas import CriticVerdict
from ..state import AgentState


def critic(state: AgentState) -> dict:
    loops = state.get("loop_count", 0)
    if loops >= settings.max_search_loops:
        print("[critic] loop limit reached, moving to writer")
        return {"needs_more": False}

    useful = [s for s in state["sources"] if s.relevant and s.summary]
    blocks = "\n".join(f"[{s.id}] {s.summary}" for s in useful)
    prompt = (
        f"Research query: {state['query']}\n\n"
        f"Source summaries collected so far:\n{blocks}\n\n"
        f"Are these enough to write a well-supported, balanced report? "
        f"If important aspects are missing, give up to 3 short keyword-style "
        f"search queries to fill the gaps. Otherwise mark sufficient."
    )
    try:
        verdict = call_structured(prompt, CriticVerdict)
    except Exception as e:
        print(f"[critic] failed ({e}); continuing to writer")
        return {"needs_more": False}

    if verdict.sufficient or not verdict.follow_up_queries:
        print("[critic] sufficient")
        return {"needs_more": False}

    print(f"[critic] gaps found, follow-ups: {verdict.follow_up_queries}")
    return {
        "needs_more": True,
        "sub_questions": verdict.follow_up_queries,
        "loop_count": loops + 1,
    }