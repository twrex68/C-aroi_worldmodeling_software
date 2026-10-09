"""Patcher (S12, agent_M, 2026-10-01): l3_uplift_field_v21 -> v22 -- --island-contract-plain-pin: THE KEPT-PLAIN SET FIXED
TO A CANDIDATE FIELD'S (R108-4: three islands rebuilt, "every other island's treatment frozen").

Why. v20's --island-contract-plain-share S keeps a seeded share of the contract bodies on v17's island recipe: the count
target floor(S x N + 0.5) over the contract bodies and the largest-remainder quotas over the (size_bin, texture) strata of
the pool. Correcting three rows of the island inventory (inventory v3, c1_island_inventory_fix_v1: KARAS_GURAN-ISL-017
large -> medium, KETHARA-ISL-040 medium -> small, KAL_TORITH-ISL-019 islet -> small and eligible) changes N (Kal Torith)
or the strata (Karas Guran), so the rule can keep OTHER islands plain than the rolled candidates did.

What v22 adds. --island-contract-plain-pin <json>: the kept-plain set is the pinned set instead of the rule's. The json is
either a Stage C report (<slug>_uplift_table.json: its uplands_v9.island_contract_v18.plain_kept.list -- the candidate
field's own record; its slug and partition must be this run's), or {"<slug>": [rows]} / {"bodies": [rows]} / [rows], each
row with "body" and "gazetteer_id" (and optionally "px"). Every pinned body must be in this run's plain POOL (the bodies
v17's island loop can build) with the same gazetteer id (and px): otherwise REFUSED. The rule still runs and is reported
beside the pin (plain_kept.pin_v22: the rule's kept set, the pinned set, rule-only and pin-only bodies) so the three
islands' fate under the rule is on record. The rest of v21 is unchanged: the pinned bodies are built by v17's island loop
exactly as the rule's kept bodies would be, every other contract body by the contract.
Off (no flag) = v21 bit-for-bit (the new code runs only under the flag). The flag needs --island-contract and
--island-contract-plain-share > 0 (REFUSED otherwise).

    python make_uplift_field_v22.py [--src l3_uplift_field_v21.py] [--out l3_uplift_field_v22.py] [--check]
(--check: rebuild the text and compare it with the existing --out; nothing is written; prints the sha256 of both.)
"""
import argparse
import hashlib
from pathlib import Path

S = Path(__file__).resolve().parents[1]
NL = chr(10)
I12 = " " * 12
I16 = " " * 16
I20 = " " * 20

HEAD_OLD = '"""' + NL + 'l3_uplift_field_v21.py --'
HEAD_NEW = ('"""' + NL + 'l3_uplift_field_v22.py -- v21 + --island-contract-plain-pin <json> (agent_M, 2026-10-01; R108-4): the kept-plain set of' + NL
            + "v20's plain share fixed to a candidate field's (its report's plain_kept list), so correcting a few inventory rows changes" + NL
            + "no other island's treatment; the rule's own pick is reported beside the pin. Off = v21 bit-for-bit." + NL + NL
            + 'l3_uplift_field_v21.py --')

ARG_OLD = ('    ap.add_argument("--island-contract-region-taper", action="store_true", help="v20: the contract core keeps the coast offset from a bound region and its membership falls to the region over it (off = v19)")' + NL
           + "    a = ap.parse_args()" + NL)
ARG_NEW = ('    ap.add_argument("--island-contract-region-taper", action="store_true", help="v20: the contract core keeps the coast offset from a bound region and its membership falls to the region over it (off = v19)")' + NL
           + '    ap.add_argument("--island-contract-plain-pin", default=None, help="v22 (R108-4): the kept-plain set fixed to a candidate\'s: a Stage C report (<slug>_uplift_table.json) or {slug: [rows]} / {bodies: [rows]} / [rows] with body + gazetteer_id (+ px); needs --island-contract-plain-share > 0 (off = v21)")' + NL
           + "    a = ap.parse_args()" + NL
           + "    if a.island_contract_plain_pin and not (a.island_contract and a.island_contract_plain_share > 0):" + NL
           + '        raise SystemExit("REFUSED v22: --island-contract-plain-pin needs --island-contract and --island-contract-plain-share > 0")' + NL)

PIN_OLD = (I12 + 'plain20 = {e_["body"] for e_ in kept20}' + NL
           + I12 + "del sup20" + NL)
PIN_NEW = (I12 + 'plain20 = {e_["body"] for e_ in kept20}' + NL
           + I12 + "pin22_rep = None" + NL
           + I12 + "if a.island_contract_plain_pin:   # v22 (R108-4): the kept-plain set fixed to a candidate's; the rule's pick reported beside it" + NL
           + I16 + 'pj22 = json.loads(Path(a.island_contract_plain_pin).read_text(encoding="utf-8"))' + NL
           + I16 + 'if isinstance(pj22, dict) and "uplands_v9" in pj22:     # a Stage C report: the candidate field\'s own record' + NL
           + I20 + 'if pj22.get("slug") not in (None, slug):' + NL
           + I20 + '    raise SystemExit(f"REFUSED v22: the pin is {pj22.get(\'slug\')}\'s report, not {slug}\'s")' + NL
           + I20 + 'pp22 = (pj22.get("inputs") or {}).get("partition")' + NL
           + I20 + "if pp22 not in (None, part.name):" + NL
           + I20 + '    raise SystemExit(f"REFUSED v22: the pin\'s partition {pp22} is not --part {part.name}")' + NL
           + I20 + 'pins22 = pj22["uplands_v9"]["island_contract_v18"]["plain_kept"]["list"]' + NL
           + I16 + "elif isinstance(pj22, dict):" + NL
           + I20 + 'pins22 = pj22[slug] if slug in pj22 else pj22["bodies"]' + NL
           + I16 + "else:" + NL
           + I20 + "pins22 = pj22" + NL
           + I16 + 'pool22 = {e_["body"]: e_ for e_ in pool20}' + NL
           + I16 + "kept22 = []; bad22 = []" + NL
           + I16 + "for p_ in pins22:" + NL
           + I20 + 'e_ = pool22.get(int(p_["body"]))' + NL
           + I20 + 'if e_ is None or p_.get("gazetteer_id") != e_["gazetteer_id"] or (p_.get("px") is not None and int(p_["px"]) != int(st18[e_["body"]]["px"])):' + NL
           + I20 + '    bad22.append(dict(body=int(p_["body"]), gazetteer_id=p_.get("gazetteer_id"), in_pool=e_ is not None))' + NL
           + I20 + "elif e_ not in kept22:" + NL
           + I20 + "    kept22.append(e_)" + NL
           + I16 + "if bad22:" + NL
           + I16 + '    raise SystemExit(f"REFUSED v22: pinned bodies not in this run\'s plain pool (or another body there): {bad22}")' + NL
           + I16 + 'rule22 = {e_["body"] for e_ in kept20}; pin22 = {e_["body"] for e_ in kept22}' + NL
           + I16 + 'brief22 = lambda e_: dict(body=e_["body"], gazetteer_id=e_["gazetteer_id"], name=e_["name"], size_bin=e_["size_bin"], texture=e_["texture"], draw=e_["draw"])' + NL
           + I16 + "pin22_rep = dict(source=str(a.island_contract_plain_pin), rule_target=nt20, rule_kept=sorted(rule22), pinned=sorted(pin22), same=(rule22 == pin22)," + NL
           + I16 + '                 rule_only=[brief22(e_) for e_ in kept20 if e_["body"] not in pin22], pin_only=[brief22(e_) for e_ in kept22 if e_["body"] not in rule22],' + NL
           + I16 + '                 note="v22: the kept-plain set is the pinned set; the strata / target above are the rule\'s")' + NL
           + I16 + "kept20 = kept22" + NL
           + I16 + 'plain20 = {e_["body"] for e_ in kept20}' + NL
           + I16 + 'print("v22 plain pin:", {k_: v_ for k_, v_ in pin22_rep.items() if k_ != "source"}, flush=True)' + NL
           + I12 + "del sup20" + NL)

REP_OLD = (I12 + "                   list=sorted(kept20, key=lambda e_: -float(e_[\"area_km2\"] or 0)))" + NL)
REP_NEW = (I12 + "                   list=sorted(kept20, key=lambda e_: -float(e_[\"area_km2\"] or 0)))" + NL
           + I12 + "if pin22_rep is not None:" + NL
           + I12 + '    plain20_rep["pin_v22"] = pin22_rep' + NL)

REPL = [(ARG_OLD, ARG_NEW), (PIN_OLD, PIN_NEW), (REP_OLD, REP_NEW)]


def build(p):
    for old, new in REPL:
        n = p.count(old)
        assert n == 1, (n, old[:160])
        p = p.replace(old, new, 1)
    assert p.count(HEAD_OLD) == 1 and p.index(HEAD_OLD) < 40, "head docstring anchor"
    p = p.replace(HEAD_OLD, HEAD_NEW, 1)
    return p


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default=str(S / "l3_uplift_field_v21.py"))
    ap.add_argument("--out", default=str(S / "l3_uplift_field_v22.py"))
    ap.add_argument("--check", action="store_true", help="rebuild and compare with the existing --out; write nothing")
    a = ap.parse_args()
    src, out = Path(a.src), Path(a.out)
    raw = src.read_bytes()
    nl = "\r\n" if b"\r\n" in raw else "\n"                     # keep the source's line endings (v21: CRLF)
    text = src.read_text(encoding="utf-8")
    assert "island_contract_plain_pin" not in text, "the source is already v22"
    p = build(text)
    compile(p, str(out), "exec")
    if a.check:
        same = out.exists() and out.read_text(encoding="utf-8") == p
        print("identical" if same else "DIFFERS", out)
        print("src sha256", hashlib.sha256(raw).hexdigest(), src.name)
        if out.exists():
            print("out sha256", hashlib.sha256(out.read_bytes()).hexdigest(), out.name)
        raise SystemExit(0 if same else 1)
    assert not out.exists(), f"{out} exists: never regenerate a producer in use"
    out.write_text(p, encoding="utf-8", newline=nl)
    print("wrote", out, "from", src.name)
    print("src sha256", hashlib.sha256(raw).hexdigest())
    print("out sha256", hashlib.sha256(out.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
