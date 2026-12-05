from ..state import AgentState
from ..tools.extract import fetch_text


MAX_CHARS = 6000


def reader(state: AgentState) -> dict:
    updated = []
    for s in state["sources"]:
        if s.full_text:                      # pehle hi padh chuke hain
            updated.append(s)
            continue

        text = fetch_text(s.url)
        if len(text) > len(s.content):       #full text better than snippet
            s = s.model_copy(update={"content": text[:MAX_CHARS], "full_text": True})
            print(f"[reader] [{s.id}] full text ({len(s.content)} chars)")
        else:
            print(f"[reader] [{s.id}] fallback to snippet: {s.url}")
        updated.append(s)

    return {"sources": updated}    
               

