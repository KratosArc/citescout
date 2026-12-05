from ..llm import call_structured
from ..schemas import BatchSummary
from ..state import AgentState

PER_SOURCE_CHARS = 2500   # batch prompt chhota rakhne ke liye


def summarizer(state: AgentState) -> dict:
    pending = [s for s in state["sources"] if not s.summary]
    if not pending:
        return {"sources": state["sources"]}

    blocks = "\n\n".join(
        f"[SOURCE {s.id}] {s.title}\n{s.content[:PER_SOURCE_CHARS]}" for s in pending
    )
    prompt = (
        f"Research query: {state['query']}\n\n"
        f"For EACH source below, return its id, a summary using ONLY facts stated in "
        f"that source's text (no outside knowledge), and whether it is relevant to the query.\n\n"
        f"{blocks}"
    )
    result = call_structured(prompt, BatchSummary)
    by_id = {item.id: item for item in result.items}

    updated = []
    for s in state["sources"]:
        item = by_id.get(s.id)
        if item:
            s = s.model_copy(update={"summary": item.summary, "relevant": item.relevant})
        updated.append(s)
    print(f"[summarizer] summarized {len(by_id)}/{len(pending)} sources in 1 call")
    return {"sources": updated}
