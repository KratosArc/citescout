import re
from ..llm import call_structured
from ..schemas import Claim, Report, WriterOutput
from ..state import AgentState



def writer(state: AgentState) -> dict:
    srcs = [s for s in state["sources"] if s.relevant and s.summary]
    blocks = "\n\n".join(f"[{s.id}] {s.title}\n{s.summary}" for s in srcs)
    prompt = (
        f"Write a clear research report answering: {state['query']}\n\n"
        f"Rules:\n"
        f"- Use ONLY facts from the numbered sources below. No outside knowledge.\n"
        f"- End every factual sentence with its citation(s) like [2] or [2][5]. "
        f"Write multiple citations as separate brackets, never [2, 5].\n"
        f"- Where sources disagree or evidence is limited, say so.\n"
        f"- Use markdown with short sections. Do NOT add a sources list; it is added later.\n"
        f"- Also list the key factual claims with the source ids that support each.\n\n"
        f"SOURCES:\n{blocks}"
    )
    out = call_structured(prompt, WriterOutput)

    valid_ids = {s.id for s in srcs}
    cited = {int(i) for i in re.findall(r"\[(\d+)\]", out.body_markdown)}
    bad = cited - valid_ids
    if bad:
        print(f"[writer] WARNING: citations to non-existent sources: {sorted(bad)}")

    used = [s for s in srcs if s.id in cited]
    sources_md = "\n".join(f"[{s.id}] {s.title}. {s.url}" for s in used)
    body = f"{out.body_markdown}\n\n## Sources\n{sources_md}"

    claims = [
        Claim(text=c.text, source_ids=[i for i in c.source_ids if i in valid_ids])
        for c in out.claims
    ]
    report = Report(title=out.title, body_markdown=body, claims=claims, sources=used)
    print(f"[writer] report ready: {len(used)} sources cited, {len(claims)} claims")
    return {"report": report}