from pydantic import BaseModel, Field


class Plan(BaseModel):
    """Planner ka output: query ke sub-questions."""
    sub_questions: list[str] = Field(
        min_length=1,
        max_length=5,
        description="Specific, searchable sub-questions that together cover the query.",
    )


class Source(BaseModel):
    id: int                      # citation number [1], [2]...
    url: str
    title: str = ""
    content: str = ""            # snippet ya full text
    summary: str = ""
    full_text: bool = False      # reader ne poora page padha ya nahi
    relevant: bool = True


class SourceSummary(BaseModel):
    """Summarizer ka LLM output."""
    summary: str = Field(
        description="3-4 sentence factual summary using ONLY information present in the text."
    )
    relevant: bool = Field(
        description="True if the text helps answer the research query, else False."
    )


class SourceSummaryItem(BaseModel):
    id: int
    summary: str = Field(description="3-4 sentence summary using ONLY facts in that source's text.")
    relevant: bool


class BatchSummary(BaseModel):
    items: list[SourceSummaryItem]


    

class Claim(BaseModel):
    text: str
    source_ids: list[int]
    verified: bool | None = None  # verifier node baad mein set karega



class CriticVerdict(BaseModel):
    """Critic ka output."""
    sufficient: bool = Field(
        description="True if the sources are enough to write a well-supported report."
    )
    follow_up_queries: list[str] = Field(
        default_factory=list,
        max_length=3,
        description="Short keyword-style web search queries (under 8 words) for missing info. Empty if sufficient.",
    )




class WriterOutput(BaseModel):
    """Writer ka LLM output."""
    title: str
    body_markdown: str = Field(
        description="Report in markdown. Every factual sentence ends with citations like [1][3]."
    )
    claims: list[Claim] = Field(
        default_factory=list,
        description="Key factual claims from the body, each with the source ids that support it.",
    )




class ClaimCheck(BaseModel):
    index: int = Field(description="Claim number exactly as given in the CLAIMS list.")
    supported: bool = Field(
        description="True only if the cited sources' text states or clearly implies the claim, including its numbers."
    )
    reason: str = Field(description="One short sentence explaining the verdict.")


class ClaimVerification(BaseModel):
    checks: list[ClaimCheck]






class Report(BaseModel):
    title: str
    body_markdown: str
    claims: list[Claim] = []
    sources: list[Source] = []