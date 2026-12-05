from citescout.nodes.verifier import verifier
from citescout.schemas import Claim, Report, Source

src = Source(
    id=1, url="http://example.com", title="Test",
    content=(
        "LoRA freezes the base model weights and trains small adapter matrices. "
        "On a 7B model, LoRA reduced GPU memory from 117 GB to 28 GB."
    ),
    full_text=True,
)
report = Report(
    title="t", body_markdown="body",
    claims=[
        Claim(text="LoRA reduced GPU memory from 117 GB to 28 GB on a 7B model.", source_ids=[1]),   # sahi
        Claim(text="LoRA makes training 50x faster than full fine-tuning.", source_ids=[1]),          # fake
        Claim(text="LoRA reduced GPU memory from 117 GB to 12 GB on a 7B model.", source_ids=[1]),    # galat number
    ],
)
out = verifier({"report": report, "sources": [src]})
for c in out["report"].claims:
    print(c.verified, "|", c.text)


# root - $env:PYTHONPATH="src"; python scripts/test_verifier_negative.py