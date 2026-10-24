"""Use the fail-closed completion helper in the held runner.

REUSE CHECK (18 October 2026): searched the code inventory, registry, S13
handoff and scripts. c1_s12_medium_chain_v16.py and s13_complete_v5.py are
the same installed repair lines; the former only changes its helper import.
No gate is qualified and no terrain producer is enabled.
"""
from hashlib import sha256
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]
SOURCE = SCRIPTS / "c1_s12_medium_chain_v16.py"
TARGET = SCRIPTS / "c1_s12_medium_chain_v17.py"
EXPECTED = "f3bc5277cfbc699f00c46f05afdc3e8a90ff130562fb71887d5154bf14fc76e4"


def main():
    raw = SOURCE.read_bytes()
    if sha256(raw).hexdigest() != EXPECTED:
        raise SystemExit("REFUSED: v16 parent differs from pinned source")
    body = raw.decode("utf-8").replace("\r\n", "\n")
    for old, new in (
        ("import s13_complete_v4 as COMPLETE", "import s13_complete_v5 as COMPLETE"),
        ("c1_s12_medium_chain_v16.py — held trusted gate contract from v15.",
         "c1_s12_medium_chain_v17.py — held fail-closed gate evidence from v16."),
    ):
        if body.count(old) != 1:
            raise SystemExit(f"REFUSED: v16 anchor count {body.count(old)} for {old!r}")
        body = body.replace(old, new)
    if TARGET.exists():
        if TARGET.read_text(encoding="utf-8") != body:
            raise SystemExit("REFUSED: v17 target exists with different content")
    else:
        TARGET.write_text(body, encoding="utf-8", newline="\n")
    print(f"v17 sha256 {sha256(TARGET.read_bytes()).hexdigest()}")


if __name__ == "__main__":
    main()
