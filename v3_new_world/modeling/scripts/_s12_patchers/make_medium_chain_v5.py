"""Fail-closed v5 of the installed medium chain, from pinned v4.

REUSE CHECK: 18 October 2026, LP_REUSE_CHECK_2026-10-18.md. Searched the
installed medium chain, s13_complete_v1, c1_tracked_run_v2 and the separate
world_model supervisor. v4 is the closest asset and is repaired in the same
line; the latter two supply useful contracts but do not replace the chain.
No terrain producer, input data or stage mathematics changes here.
"""
from hashlib import sha256
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]
SOURCE = SCRIPTS / "c1_s12_medium_chain_v4.py"
TARGET = SCRIPTS / "c1_s12_medium_chain_v5.py"
EXPECTED = "8df24c2039e18650bc1769d6a58f559e4986a25d7a0bd7da970f0a5e406d140f"


def main():
    raw = SOURCE.read_bytes()
    if sha256(raw).hexdigest() != EXPECTED:
        raise SystemExit("REFUSED: v4 parent differs from pinned source")
    text = raw.decode("utf-8")
    old = "c1_s12_medium_chain_v4.py — completion/retry safety repair of v3."
    new = "c1_s12_medium_chain_v5.py — fail-closed hold repair of v4."
    if text.count(old) != 1:
        raise SystemExit("REFUSED: v4 header anchor differs")
    text = text.replace(old, new)
    old = """        if a.dry:
            return True
        for n in needs:
"""
    new = """        if a.dry:
            return True
        if not RUN_ENABLED:
            raise SystemExit(f"HOLD before {name}: dependency and completion audit is open; no launch or reuse")
        for n in needs:
"""
    if text.count(old) != 1:
        raise SystemExit("REFUSED: v4 step anchor differs")
    text = text.replace(old, new)
    old = """        if not RUN_ENABLED:
            raise SystemExit(f"HOLD before {name}: v4 has no production launch until implicit dependencies and completion gates are audited")
        full = [sys.executable, "c1_tracked_run_v2.py", "--retries", "0", "--authority", AUTH,
"""
    new = """        full = [sys.executable, "c1_tracked_run_v2.py", "--retries", "0", "--authority", AUTH,
"""
    if text.count(old) != 1:
        raise SystemExit("REFUSED: v4 launch anchor differs")
    text = text.replace(old, new)
    if TARGET.exists():
        if TARGET.read_text(encoding="utf-8") != text:
            raise SystemExit("REFUSED: v5 target exists with different content")
    else:
        TARGET.write_text(text, encoding="utf-8")
    print(f"v5 sha256 {sha256(TARGET.read_bytes()).hexdigest()}")


if __name__ == "__main__":
    main()
