from citescout.nodes import critic as mod
from citescout.schemas import CriticVerdict, Source


def _state(loops=0):
    return {
        "query": "q",
        "loop_count": loops,
        "sources": [Source(id=1, url="http://a.com", summary="s", relevant=True)],
    }


def test_stops_at_loop_limit_without_calling_llm(monkeypatch):
    monkeypatch.setattr(mod.settings, "max_search_loops", 2)

    def boom(*a, **k):
        raise AssertionError("LLM should not be called")

    monkeypatch.setattr(mod, "call_structured", boom)
    assert mod.critic(_state(loops=2)) == {"needs_more": False}


def test_gaps_trigger_followup_and_increment_loop(monkeypatch):
    monkeypatch.setattr(mod.settings, "max_search_loops", 2)
    monkeypatch.setattr(
        mod, "call_structured",
        lambda p, s: CriticVerdict(sufficient=False, follow_up_queries=["lora rank"]),
    )
    out = mod.critic(_state(loops=0))
    assert out["needs_more"] is True
    assert out["sub_questions"] == ["lora rank"]
    assert out["loop_count"] == 1


def test_llm_failure_falls_through_to_writer(monkeypatch):
    monkeypatch.setattr(mod.settings, "max_search_loops", 2)

    def fail(*a, **k):
        raise RuntimeError("quota")

    monkeypatch.setattr(mod, "call_structured", fail)
    assert mod.critic(_state(loops=0)) == {"needs_more": False}

