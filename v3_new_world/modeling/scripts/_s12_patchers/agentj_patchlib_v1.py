"""agentj_patchlib_v1.py -- the shared body of agent_J's geometry patchers (2026-09-29): anchored string replacements, each
anchor asserted to occur exactly once, the head docstring extended, forbidden direct-geometry calls asserted gone, the
source's line endings kept, and a --check mode (rebuild the text, compare it with the existing --out, write nothing, print
the sha256 of both). A patcher never overwrites an existing --out.
"""
import argparse
import hashlib
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent


def build(text, repl, head_old, head_new, forbid=()):
    for old, new in repl:
        n = text.count(old)
        assert n == 1, f"anchor occurs {n} times: {old[:90]!r}"
        text = text.replace(old, new, 1)
    idx = text.find(head_old)
    assert 0 <= idx < 200, "head docstring anchor not at the head"
    text = text[:idx] + head_new + text[idx + len(head_old):]
    for pat in forbid:
        assert pat not in text, f"a direct geometry call is left: {pat!r}"
    return text


def run(repl, head_old, head_new, src_default, out_default, forbid=(), marker="SGEO"):
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default=str(src_default))
    ap.add_argument("--out", default=str(out_default))
    ap.add_argument("--check", action="store_true", help="rebuild and compare with the existing --out; write nothing")
    a = ap.parse_args()
    src, out = Path(a.src), Path(a.out)
    raw = src.read_bytes()
    nl = "\r\n" if b"\r\n" in raw else "\n"                   # keep the source's line endings
    text = src.read_text(encoding="utf-8")
    assert marker not in text, f"the source already carries {marker}: already patched?"
    out_text = build(text, repl, head_old, head_new, forbid)
    compile(out_text, str(out), "exec")
    if a.check:
        same = out.exists() and out.read_text(encoding="utf-8") == out_text
        print("identical" if same else "DIFFERS", out)
        print("src sha256", hashlib.sha256(raw).hexdigest(), src.name)
        if out.exists():
            print("out sha256", hashlib.sha256(out.read_bytes()).hexdigest(), out.name)
        raise SystemExit(0 if same else 1)
    if out.exists():
        raise SystemExit(f"REFUSED: {out} exists")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(out_text, encoding="utf-8", newline=nl)
    print(f"wrote {out} from {src.name}")
    print("out sha256", hashlib.sha256(out.read_bytes()).hexdigest())
