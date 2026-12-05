from citescout.nodes import writer as mod
from citescout.schemas import Claim, Source, WriterOutput


def test_lists_only_cited_sources_and_flags_fake_citation(monkeypatch, capsys):
    srcs = [
        Source(id=1, url="http://a.com", title="A", summary="s"),
        Source(id=2, url="http://b.com", title="B", summary="s"),
    ]
    out = WriterOutput(
        title="T",
        body_markdown="Fact [1]. Fake [9].",
        claims=[Claim(text="c", source_ids=[1, 9])],
    )
    monkeypatch.setattr(mod, "call_structured", lambda p, s: out)

    report = mod.writer({"query": "q", "sources": srcs})["report"]

    assert "http://a.com" in report.body_markdown
    assert "http://b.com" not in report.body_markdown     # uncited source nahi aana chahiye
    assert report.claims[0].source_ids == [1]              # fake id 9 hat gayi
    assert "WARNING" in capsys.readouterr().out
      