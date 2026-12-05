from ..schemas import Source
from ..state import AgentState
from ..tools.search import web_search


def searcher(state: AgentState) -> dict:
    sources = list(state.get("sources", []))
    seen_urls = {s.url for s in sources}

    for question in state["sub_questions"]:
        try:
            results = web_search(question)
        except Exception as e:
            print(f"[searcher] failed for '{question}': {e}")
            continue  # ek query fail hone pe poora run na ruke

        for r in results:
            url = r["url"]
            if url in seen_urls:
                continue
            seen_urls.add(url)
            sources.append(
                Source(
                    id=len(sources) + 1,
                    url=url,
                    title=r.get("title", ""),
                    content=r.get("content", ""),
                )
            )

    return {"sources": sources}
