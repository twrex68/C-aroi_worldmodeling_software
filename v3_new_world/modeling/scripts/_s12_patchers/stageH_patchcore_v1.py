"""Agent K (2026-10-01): the shared core of the Stage H post-D patchers (make_*_stageH.py): replace each anchor exactly once,
prepend a version paragraph after the module docstring's opening quotes, compile, and either write the new file (refusing an
existing one) or --check it against an existing file. Every patcher's changes are ARGUMENT-ONLY or IMPORT-ONLY with defaults
that reproduce the source's expressions, so the source's sheets are served by the same code path."""
import argparse
import hashlib
from pathlib import Path


def build(text, repl, head_old, head_new, forbid=()):
    for old, new in repl:
        n = text.count(old)
        assert n == 1, f"anchor occurs {n} times: {old[:100]!r}"
        text = text.replace(old, new, 1)
    if head_old is not None:
        idx = text.find(head_old)
        assert 0 <= idx < 400, "head docstring anchor not at the head"
        text = text[:idx] + head_new + text[idx + len(head_old):]
    for pat in forbid:
        assert pat not in text, f"left in the output: {pat!r}"
    return text


def run(repl, head_old, head_new, src_must_start=None, forbid=(), default_src=None, default_out=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default=default_src, required=default_src is None)
    ap.add_argument("--out", default=default_out, required=default_out is None)
    ap.add_argument("--check", action="store_true", help="rebuild and compare with the existing --out; write nothing")
    a = ap.parse_args()
    src, out = Path(a.src), Path(a.out)
    raw = src.read_bytes()
    nl = "\r\n" if b"\r\n" in raw else "\n"
    text = src.read_text(encoding="utf-8")
    if src_must_start is not None:
        assert text.startswith(src_must_start), f"unexpected source head: {text[:80]!r}"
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
    print(f"wrote {out} from {src}")
    print("src sha256", hashlib.sha256(raw).hexdigest())
    print("out sha256", hashlib.sha256(out.read_bytes()).hexdigest())
