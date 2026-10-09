"""errata_e003.py -- add E003 (the loader pointer re-point after freeze v16) to registry/PROVENANCE_ERRATA.json."""
import json
from pathlib import Path

p = Path(__file__).resolve().parents[2] / "registry/PROVENANCE_ERRATA.json"
d = json.loads(p.read_text(encoding="utf-8"))
assert not any(e["id"] == "E003" for e in d["errata"])
d["errata"].append(dict(
    id="E003", added="2026-09-23",
    generation="climate_stage_freeze_20260922_v16.json (entry code_cearoi_climate_loader_v1)",
    field="sha256 of cearoi_climate_loader_v1.py",
    declared="41a6682dc07b7b598fa1cc6c4ac1854bcff7939c042449f83aa77a73cd8bc313 (the file as hashed when v16 was cut)",
    correct="both hashes are genuine; the working file has been bcfb290e3588741d... since 2026-09-23T05:11:32Z",
    evidence="Freeze v16 was cut while the loader's FREEZE pointer still named v15; the pointer line was then edited "
             "v15 -> v16 (session transcript 2026-09-23T05:11:32Z, the standing re-point that follows every production "
             "freeze). That single line is the whole difference: _s10_patchers/recover_loader_v16_state.py reverts it and "
             "reproduces 41a6682d... EXACTLY; the recovered text is stored at registry/code_store/41/41a6682d...py and the "
             "current text at registry/code_store/bc/bcfb290e...py. No numerics differ. Every tracked run (first: "
             "l7_koppen_20260922_v3_trk1, 2026-09-22T23:57:38) ran the bcfb version. Consequence: every experiment freeze "
             "cut after v16 lists code_cearoi_climate_loader_v1 as differing from v16 -- expected, not an override."))
p.write_text(json.dumps(d, indent=1, ensure_ascii=False), encoding="utf-8")
print("E003 added")
