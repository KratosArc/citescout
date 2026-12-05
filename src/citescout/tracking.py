from langchain_core.callbacks import UsageMetadataCallbackHandler

usage_handler = UsageMetadataCallbackHandler()
_calls = 0


def count_call() -> None:
    global _calls
    _calls += 1


def totals() -> dict:
    inp = out = 0
    for m in usage_handler.usage_metadata.values():
        inp += m.get("input_tokens", 0)
        out += m.get("output_tokens", 0)
    return {"llm_calls": _calls, "input_tokens": inp, "output_tokens": out}   