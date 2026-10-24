"""Carry exact accepted predecessor identities through the held medium chain.

REUSE CHECK (18 October 2026): searched the code inventory, production chain,
completion helper, provenance helper and LP reuse handoff. Extend medium chain
v8; s13_complete_v2 already validates exact hashes and scientific acceptance.
The v8 caller passed no current hashes for predecessor directories, so reuse
was permanently refused even if an independently accepted record existed.
This patch adds only in-run identity bookkeeping; no model or runner fork.
"""
from hashlib import sha256
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]
SOURCE = SCRIPTS / "c1_s12_medium_chain_v8.py"
TARGET = SCRIPTS / "c1_s12_medium_chain_v9.py"
EXPECTED = "cd158887b0c201710ea1a4056c9a902a393754e38db75bd3d5f092f4b63bdf85"


def replace_once(text, old, new):
    if text.count(old) != 1:
        raise SystemExit(f"REFUSED: v8 anchor count {text.count(old)} for {old[:72]!r}")
    return text.replace(old, new)


def main():
    raw = SOURCE.read_bytes()
    if sha256(raw).hexdigest() != EXPECTED:
        raise SystemExit("REFUSED: v8 parent differs from pinned source")
    text = raw.decode("utf-8").replace("\r\n", "\n")
    text = replace_once(text,
        'c1_s12_medium_chain_v8.py — held Stage C source-input closure from v7.',
        'c1_s12_medium_chain_v9.py — held exact predecessor reuse from v8.')
    text = replace_once(text,
        '''    log = []

    def step(name, out, why, cmd, needs=()):''',
        '''    log = []
    verified_stages = {}

    def step(name, out, why, cmd, needs=()):''')
    text = replace_once(text,
        '''        for n in needs:
            dep = (HERE / n).resolve()
            ok, reasons = COMPLETE.stage_reusable(dep)
            if not ok:
                raise SystemExit(f"STOPPED before {name}: dependency {n} is not complete: {reasons}")''',
        '''        for n in needs:
            dep = (HERE / n).resolve()
            identity = verified_stages.get(dep)
            if identity is None:
                raise SystemExit(f"STOPPED before {name}: dependency {n} has no verified current identity")
            ok, reasons = COMPLETE.stage_reusable(dep, *identity)
            if not ok:
                raise SystemExit(f"STOPPED before {name}: dependency {n} is not accepted: {reasons}")''')
    text = replace_once(text,
        '''            print(f"== SKIP {name} (validated COMPLETE)", flush=True)
            return True''',
        '''            verified_stages[out_dir] = (inputs, code)
            print(f"== SKIP {name} (validated COMPLETE and scientific acceptance)", flush=True)
            return True''')
    if TARGET.exists():
        if TARGET.read_text(encoding="utf-8") != text:
            raise SystemExit("REFUSED: v9 target exists with different content")
    else:
        TARGET.write_text(text, encoding="utf-8")
    print(f"v9 sha256 {sha256(TARGET.read_bytes()).hexdigest()}")


if __name__ == "__main__":
    main()
