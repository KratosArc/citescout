from typing import TypedDict

from .schemas import Report, Source


class AgentState(TypedDict, total=False):
    query: str
    sub_questions: list[str]
    sources: list[Source]
    loop_count: int
    needs_more: bool
    report: Report
    verifier_error = str
