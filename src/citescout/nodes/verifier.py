from ..llm import call_structured
from ..schemas import ClaimVerification
from ..state import AgentState



def verifier(state: AgentState) -> dict:
    report = state["report"]
    by_id = {s.id: s for s in state["sources"]}

    # Sirf wo claims check hongi jinke kisi cited source ka full text hai
    checkable = {
        i for i, c in enumerate(report.claims, 1)
        if any(by_id[sid].full_text for sid in c.source_ids if sid in by_id)
    }
    if not checkable:
        print("[verifier] nothing checkable")
        return {}

    needed = sorted({
        sid for i in checkable for sid in report.claims[i - 1].source_ids
        if sid in by_id and by_id[sid].full_text
    })
    sources_block = "\n\n".join(f"[SOURCE {sid}]\n{by_id[sid].content}" for sid in needed)
    claims_block = "\n".join(
        f"{i}. {report.claims[i - 1].text} (cited: {report.claims[i - 1].source_ids})"
        for i in sorted(checkable)
    )
    prompt = (
        "You are a strict fact-checker. For each numbered claim, judge it ONLY against "
        "the text of the sources it cites. Numbers and comparisons must match. "
        "If the cited text does not mention the claim, mark supported=false. "
        "Do not use outside knowledge.\n\n"
        f"SOURCES:\n{sources_block}\n\nCLAIMS:\n{claims_block}"
    )
    try:
        out = call_structured(prompt, ClaimVerification)
    except Exception as e:
        print(f"[verifier] failed ({e}); claims left unverified")
        return {"verifier_error": str(e)}

    verdicts = {c.index: c for c in out.checks}
    claims, notes = [], []
    for i, c in enumerate(report.claims, 1):
        v = verdicts.get(i) if i in checkable else None
        claims.append(c.model_copy(update={"verified": v.supported if v else None}))
        if v and not v.supported:
            notes.append(f"- {c.text} ({v.reason})")

    ok = sum(c.verified is True for c in claims)
    bad = sum(c.verified is False for c in claims)
    print(f"[verifier] supported={ok}, unsupported={bad}, unverifiable={len(claims) - ok - bad}")

    body = report.body_markdown
    if notes:
        body += "\n\n## Verification notes\nCould not confirm in the cited sources:\n" + "\n".join(notes)
    return {"report": report.model_copy(update={"claims": claims, "body_markdown": body})}  
