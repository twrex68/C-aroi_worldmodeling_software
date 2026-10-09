r"""make_medium_stage_args_v1.py (the integrator, 2026-10-03) -- freezes each sheet's CURRENT stage arguments for the medium update.

Source: runner_prov's provenance trace of the eleven final candidates (audit F80), copied beside this script as
`medium_stage_commands_trace_v1.json`. For every sheet it keeps the recorded arguments of Stage C, D, the seam, E and F and
REMOVES only what the medium chain re-supplies, by flag (never by pattern):
  all stages: --slug, and the bare out token (the stage's own folder);
  Stage C:    --fjord-regions <v> (re-supplied from the author's districts, R122-1/R125);
  Stage D:    --field, --work, --tag, and the v36 tile-reuse flags --sig-field-as / --tile-plan / --tile-plan-ref (every
              tile re-grows in the medium update);
  seam:       --lem, --field;   E: --field, --lem;   F: --field, --lem, --glacial.
Fixed inputs inside the arguments (ranges, promotion, regions, the island inventory, Karas Guran / Kethara's
--island-contract-plain-pin table) are kept verbatim. Farhold is not part of the medium update.

Usage: python make_medium_stage_args_v1.py [--check]   -> writes ..\s12_medium_stage_args_v1.json
"""
import hashlib, json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE / "medium_stage_commands_trace_v1.json"
OUT = HERE.parent / "s12_medium_stage_args_v1.json"
SHEETS = ["ela_tarem", "lp", "arisca_ulthwain", "alturasia", "kal_torith", "karas_guran", "kethara", "kal_ushar", "maris",
          "sironia", "polnaria"]
DROP = {"stageC": {"--fjord-regions"},
        "driver": {"--field", "--work", "--tag", "--sig-field-as", "--tile-plan", "--tile-plan-ref"},
        "seam": {"--lem", "--field"}, "glacial": {"--field", "--lem"}, "plains": {"--field", "--lem", "--glacial"}}
KIND = [("l3_uplift_field", "stageC"), ("l3_mountain_lem", "driver"), ("l3_seam_grade", "seam"), ("l3_glacial", "glacial"),
        ("l3_plains_stage", "plains")]


def strip(args, stage_folder, drop):
    out_tok = f"../intermediates/rf1/{stage_folder}"
    res, i = [], 0
    while i < len(args):
        a = str(args[i])
        if a == "--slug" or a in drop:
            i += 2; continue
        if a == out_tok:
            i += 1; continue
        res.append(a); i += 1
    return res


def main():
    trace = json.loads(SRC.read_text(encoding="utf-8"))
    res = dict(_source=SRC.name, _source_sha256=hashlib.sha256(SRC.read_bytes()).hexdigest(), sheets={})
    for slug in SHEETS:
        chain = trace[slug]["chain"]
        rec = {}
        d_stage = next(st for st in chain if st["producer"].startswith("l3_mountain_lem"))
        a = d_stage["args"]; fld = str(a[a.index("--field") + 1]).rsplit("/", 1)[-1]
        for pre, kind in KIND:
            cands = [st for st in chain if st["producer"].startswith(pre)]
            if kind == "stageC":                          # the field Stage D actually used (KG/KE: the pinned v22 one)
                cands = [st for st in cands if st["stage"] == fld]
            assert len(cands) == 1, (slug, kind, [c["stage"] for c in cands])
            st = cands[0]
            rec[kind] = dict(was=st["producer"], from_stage=st["stage"], args=strip(st["args"], st["stage"], DROP[kind]))
        integ = next(st for st in chain if st["producer"].startswith("l3_drainage_integrity"))
        ia = integ["args"]; rec["partition"] = str(ia[ia.index("--partition") + 1])
        res["sheets"][slug] = rec
    txt = json.dumps(res, indent=1, ensure_ascii=False) + "\n"
    if "--check" in sys.argv:
        print("identical" if OUT.exists() and OUT.read_text(encoding="utf-8") == txt else "DIFFERS"); return
    if OUT.exists():
        raise SystemExit(f"REFUSED: {OUT} exists")
    OUT.write_text(txt, encoding="utf-8", newline="")
    print("wrote", OUT, hashlib.sha256(txt.encode("utf-8")).hexdigest())


if __name__ == "__main__":
    main()
