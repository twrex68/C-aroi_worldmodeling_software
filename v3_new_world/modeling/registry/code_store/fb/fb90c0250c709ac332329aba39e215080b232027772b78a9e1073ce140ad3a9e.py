"""make_registry_v5.py -- build c1_generation_registry_v5.py from v4 (exact-match replacement): tolerate provenance
sidecars without a `code` or `inputs` block (the pass-2 backfilled chain-log sidecars carry run.chain_script instead).
Numbers and grading rules otherwise unchanged."""
from pathlib import Path

D = Path(__file__).resolve().parents[1]
dst = D / "c1_generation_registry_v5.py"
assert not dst.exists()
s = (D / "c1_generation_registry_v4.py").read_text(encoding="utf-8")


def R(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:70])
    s = s.replace(a, b)


R('"""\nc1_generation_registry_v4.py', '"""\nc1_generation_registry_v5.py -- v4 + provenance sidecars WITHOUT a `code` / `inputs` block are read, not '
  'crashed on (the R81 pass-2 backfilled chain-log sidecars record run.chain_script and backfill.by instead): the declared '
  'producer falls back code.producer -> run.chain_script -> backfill.by. Nothing else changes.\n\nc1_generation_registry_v4.py')
R('''            dec, src = prov["code"]["producer"]["path"], "tracked-run PROVENANCE.json"''',
  '''            _p = ((prov.get("code") or {}).get("producer") or (prov.get("run") or {}).get("chain_script")
                  or (prov.get("backfill") or {}).get("by") or {})
            dec, src = _p.get("path"), ("tracked-run PROVENANCE.json" if prov.get("code") else "backfilled provenance sidecar")''')
R('''        inputs = prov["inputs"] if prov else (''', '''        inputs = prov.get("inputs") if prov else (''')
dst.write_text(s, encoding="utf-8")
print("wrote", dst.name)
