from typing import TypeVar

from langchain_core.language_models.chat_models import BaseChatModel
from pydantic import BaseModel
from tenacity import retry, stop_after_attempt, wait_exponential
from tenacity import retry, retry_if_exception, stop_after_attempt, wait_exponential
from .tracking import count_call, usage_handler




from .config import settings

T = TypeVar("T", bound=BaseModel)


def _is_retryable(e: Exception) -> bool:
    msg = str(e)
    if "PerDay" in msg or "per day" in msg:
        return False        # daily quota: retry se kuch nahi hoga
    return True



def get_llm() -> BaseChatModel:
    p = settings.llm_provider
    if p == "gemini":
        from langchain_google_genai import ChatGoogleGenerativeAI
        return ChatGoogleGenerativeAI(
            model=settings.llm_model,
            temperature=settings.temperature,
            google_api_key=settings.google_api_key,
        )
    if p == "groq":
        from langchain_groq import ChatGroq
        return ChatGroq(
            model=settings.llm_model,
            temperature=settings.temperature,
            api_key=settings.groq_api_key,
        )
    if p == "openai":
        from langchain_openai import ChatOpenAI
        return ChatOpenAI(
            model=settings.llm_model,
            temperature=settings.temperature,
            api_key=settings.openai_api_key,
        )
    raise ValueError(f"Unknown LLM_PROVIDER: {p}")


@retry(
    retry=retry_if_exception(_is_retryable),
    stop=stop_after_attempt(4),
    wait=wait_exponential(multiplier=1, min=2, max=30),
    reraise=True,
)


def call_structured(prompt: str, schema: type[T]) -> T:
    """LLM call jo seedha validated Pydantic object return karta hai."""
    llm = get_llm().with_structured_output(schema)
    count_call()
    return llm.invoke(prompt, config={"callbacks": [usage_handler]})
