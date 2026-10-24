"""Use the trusted-contract completion gate in the held runner.

REUSE CHECK (18 October 2026): searched the code inventory, registry, S13
handoff and scripts. c1_s12_medium_chain_v15.py is the one runner and
s13_complete_v4.py is the same completion line; this patch only changes its
helper import. A qualified gate contract is deliberately not yet installed.
"""
from hashlib import sha256
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]
SOURCE = SCRIPTS / "c1_s12_medium_chain_v15.py"
TARGET = SCRIPTS / "c1_s12_medium_chain_v16.py"
EXPECTED = "f76e6f4827efe80b7ebef95a015e43ed6524032f56223271c839c09bbf665aad"


def main():
    raw = SOURCE.read_bytes()
    if sha256(raw).hexdigest() != EXPECTED:
        raise SystemExit("REFUSED: v15 parent differs from pinned source")
    body = raw.decode("utf-8").replace("\r\n", "\n")
    for old, new in (
        ("import s13_complete_v3 as COMPLETE", "import s13_complete_v4 as COMPLETE"),
        ("c1_s12_medium_chain_v15.py — held acceptance bundle binding from v14.",
         "c1_s12_medium_chain_v16.py — held trusted gate contract from v15."),
    ):
        if body.count(old) != 1:
            raise SystemExit(f"REFUSED: v15 anchor count {body.count(old)} for {old!r}")
        body = body.replace(old, new)
    if TARGET.exists():
        if TARGET.read_text(encoding="utf-8") != body:
            raise SystemExit("REFUSED: v16 target exists with different content")
    else:
        TARGET.write_text(body, encoding="utf-8", newline="\n")
    print(f"v16 sha256 {sha256(TARGET.read_bytes()).hexdigest()}")


if __name__ == "__main__":
    main()
