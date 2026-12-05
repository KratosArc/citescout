import pytest
from citescout.nodes import searcher as mod


def test_dedupes_urls_and_numbers_ids(monkeypatch):
    fake = {
        "q1": [{"url": "http://a.com", "title": "A", "content": "x"},
               {"url": "http://b.com", "title": "B", "content": "y"}],
        "q2": [{"url": "http://a.com", "title": "A", "content": "x"},
               {"url": "http://c.com", "title": "C", "content": "z"}],
    }
    monkeypatch.setattr(mod, "web_search", lambda q: fake[q])
    out = mod.searcher({"sub_questions": ["q1", "q2"]})
    assert [s.url for s in out["sources"]] == ["http://a.com", "http://b.com", "http://c.com"]
    assert [s.id for s in out["sources"]] == [1, 2, 3]


def test_one_failing_query_does_not_crash(monkeypatch):
    def fake(q):
        if q == "bad":
            raise RuntimeError("boom")
        return [{"url": "http://a.com", "title": "A", "content": "x"}]

    monkeypatch.setattr(mod, "web_search", fake)
    out = mod.searcher({"sub_questions": ["bad", "good"]})
    assert len(out["sources"]) == 1


@pytest.mark.xfail(reason="URL normalization not implemented yet")
def test_same_page_with_different_url_forms_is_deduped(monkeypatch):
    results = [
        {"url": "http://a.com/post", "title": "A", "content": "x"},
        {"url": "http://a.com/post/", "title": "A", "content": "x"},
        {"url": "http://a.com/post?utm_source=x", "title": "A", "content": "x"},
    ]
    monkeypatch.setattr(mod, "web_search", lambda q: results)
    out = mod.searcher({"sub_questions": ["q"]})
    assert len(out["sources"]) == 1
