#!/usr/bin/env python3
"""
make_mountain_lem_v29.py -- driver v29 = v28 + the fjord DISSECTION TIME carried inside the fjord-detail set (t=NN in
--fjord-detail-set; the coordinator, 2026-09-27, for the Kethara refit on agent_G's pick G5). Flag off = v27 bit-exact.

Why: G5 (the pick: "rel=24:0;kvar=0;peakfit=1" with --upl-t 1:50,2:25,3:12) needs the fjord time 50 Myr, but --upl-t is part
of the BASE tile signature: changing it re-rolls every tile of the sheet (the giant range tiles too). v29 carries the fjord
time in the set instead:
  * t=NN (Myr; FJD_T = 0 = off, the type clock of --upl-t / UPL_T_MYR kept) replaces the type-1 entry of the transient's T
    right after --upl-t is read, so every use of it is exactly --upl-t 1:NN's (the type-1 cells' clock, the plateau lones and
    hills that take their nearest upland cell's clock, the report); --upl-t stays at the chain's 2:25,3:12 and the base
    signature is unchanged;
  * t > 0 with a type-1 entry in --upl-t is REFUSED (one source for the fjord time);
  * the affected set of the tile signature gains every type-1 domain cell and every plateau stamp (lone / hill on a plateau)
    whose nearest upland cell is type 1 (their clock changes with t); the suffix is "|fd29:<the model's inputs of the set,
    t included>" (v28's "|fd28:" renamed; peakfit / peakk stay out of it): only the tiles holding a changed fjord cell or
    such a stamp re-roll, the rest keep v27's signature and resume;
  * report fjord_detail_v28 (the key kept) gains fjord_time_v29: t, the type clock it replaced, the cells it reaches.

    python make_mountain_lem_v29.py [--src scripts/l3_mountain_lem_v28.py] [--out scripts/l3_mountain_lem_v29.py]
"""
import argparse
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPTS = HERE.parent

HEAD_OLD = "\"\"\"\n"
HEAD_NEW = ("\"\"\"\n"
            "v29 (2026-09-27, agent_G; the Kethara refit on G5): the fjord DISSECTION TIME carried inside the fjord-detail set --\n"
            "t=NN in --fjord-detail-set replaces the type-1 entry of the transient's T (exactly --upl-t 1:NN's use), so --upl-t\n"
            "stays at the chain's value and the base tile signature is unchanged; t > 0 with a type-1 --upl-t entry is refused; the\n"
            "affected set gains the type-1 cells and the plateau stamps on their clock, suffix |fd29:<model inputs incl. t>; report\n"
            "fjord_detail_v28.fjord_time_v29. Flag off == v27 bit-exact.\n")

REPL = [
    # 1. the constant
    ("FJD_PEAK_K = 1.4                           #   its p99 meets the peak margin, the means re-met, the knee cap at upl_mean + K (upl_peak - upl_mean)\n",
     "FJD_PEAK_K = 1.4                           #   its p99 meets the peak margin, the means re-met, the knee cap at upl_mean + K (upl_peak - upl_mean)\n"
     "FJD_T = 0.0                                # v29: the fjord (type-1) dissection time in Myr carried in the set (t=NN); 0 = the type clock of --upl-t / UPL_T_MYR\n"),
    # 2. the set: the key, its default, its check
    ("               acc=float(FJD_ACC), accd=float(FJD_ACCD), ufrac=float(FJD_UFRAC), peakfit=float(FJD_PEAKFIT), peakk=float(FJD_PEAK_K))\n",
     "               acc=float(FJD_ACC), accd=float(FJD_ACCD), ufrac=float(FJD_UFRAC), peakfit=float(FJD_PEAKFIT), peakk=float(FJD_PEAK_K),\n"
     "               t=float(FJD_T))\n"),
    ("            elif k_ in (\"kvar\", \"acc\", \"accd\", \"ufrac\", \"peakfit\", \"peakk\"):\n",
     "            elif k_ in (\"kvar\", \"acc\", \"accd\", \"ufrac\", \"peakfit\", \"peakk\", \"t\"):\n"),
    ("(keys rel, kvar, ksc, acc, accd, ufrac, peakfit, peakk)",
     "(keys rel, kvar, ksc, acc, accd, ufrac, peakfit, peakk, t)"),
    ("        raise SystemExit(f\"REFUSED v28: ufrac must lie in [0, 1], peakfit 0 or 1, peakk in [1, 2] (got {cfg})\")\n",
     "        raise SystemExit(f\"REFUSED v28: ufrac must lie in [0, 1], peakfit 0 or 1, peakk in [1, 2] (got {cfg})\")\n"
     "    if not (cfg[\"t\"] >= 0.0):\n"
     "        raise SystemExit(f\"REFUSED v29: t (the fjord dissection time, Myr) must be >= 0 (got {cfg['t']})\")\n"),
    # 3. the flag's help
    ("ufrac=1;peakfit=0;peakk=1.4' (acc 0 = the field's channel-initiation area kept; ufrac = the fjord run uplift multiplier; peakfit 1 = the fjord peak fit; needs --fjord-detail)\")\n",
     "ufrac=1;peakfit=0;peakk=1.4;t=0' (acc 0 = the field's channel-initiation area kept; ufrac = the fjord run uplift multiplier; peakfit 1 = the fjord peak fit; v29: t = the fjord dissection time in Myr, replacing --upl-t's type-1 entry, 0 = off; needs --fjord-detail)\")\n"),
    # 4. one source for the fjord time
    ("    fjd_cfg = parse_fjord_detail_set(a.fjord_detail_set) if a.fjord_detail else None     # v28: refuse a bad set before any work\n",
     "    fjd_cfg = parse_fjord_detail_set(a.fjord_detail_set) if a.fjord_detail else None     # v28: refuse a bad set before any work\n"
     "    if fjd_cfg is not None and fjd_cfg['t'] > 0 and any(q_.split(':')[0].strip() == '1' for q_ in a.upl_t.split(',') if q_.strip()):\n"
     "        raise SystemExit(\"REFUSED v29: the fjord time is given twice (--fjord-detail-set t=... and --upl-t 1:...); use one\")\n"),
    # 5. the state
    ("    fjd_aff = None; fjd_sig = ''; fjd_dw = None     # v28 (--fjord-detail): the changed cells, the tile signature suffix, the distance to water\n",
     "    fjd_aff = None; fjd_sig = ''; fjd_dw = None     # v28 (--fjord-detail): the changed cells, the tile signature suffix, the distance to water\n"
     "    fjd_lm1 = None; fjd_t_prev = None               # v29: the plateau stamps on a fjord cell's clock; the type clock t replaced\n"),
    # 6. the fjord time replaces the type-1 entry of T (exactly --upl-t 1:NN)
    ("                k_, v_ = kv_.split(':'); T_my[int(k_)] = float(v_)\n",
     "                k_, v_ = kv_.split(':'); T_my[int(k_)] = float(v_)\n"
     "            if fjd_cfg is not None and fjd_cfg['t'] > 0:\n"
     "                fjd_t_prev = T_my.get(1)\n"
     "                T_my[1] = float(fjd_cfg['t'])       # v29: the fjord dissection time from the set (the base signature keeps --upl-t)\n"),
    # 7. the plateau stamps that take a fjord cell's clock
    ("                ft[lm] = ft[ny_[lm], nx_[lm]]\n",
     "                ft[lm] = ft[ny_[lm], nx_[lm]]\n"
     "                if fjd_cfg is not None and fjd_cfg['t'] > 0:\n"
     "                    fjd_lm1 = np.zeros((H, W), bool); fjd_lm1[lm] = upl[ny_[lm], nx_[lm]] == 1     # v29: on a fjord cell's clock\n"),
    # 8. the affected set and the suffix
    ("                    fjd_aff = mfd.copy()\n",
     "                    fjd_aff = mfd.copy()\n"
     "                    t29 = None\n"
     "                    if fjd_cfg['t'] > 0:\n"
     "                        fjd_aff |= UM & (upl == 1)          # v29: every type-1 domain cell's clock changes (pass cells included)\n"
     "                        if fjd_lm1 is not None:\n"
     "                            fjd_aff |= fjd_lm1\n"
     "                        t29 = dict(t_myr=fjd_cfg['t'], type_clock_replaced_myr=fjd_t_prev, type1_px=int((UM & (upl == 1)).sum()),\n"
     "                                   plateau_stamps_on_fjord_clock_px=int(fjd_lm1.sum()) if fjd_lm1 is not None else 0, affected_px=int(fjd_aff.sum()))\n"),
    ("                    fjd_sig = '|fd28:' + json.dumps({k_: v_ for k_, v_ in fjd_cfg.items() if k_ not in ('peakfit', 'peakk')}, sort_keys=True)   # the model's inputs only (the peak fit is post-model)\n",
     "                    fjd_sig = '|fd29:' + json.dumps({k_: v_ for k_, v_ in fjd_cfg.items() if k_ not in ('peakfit', 'peakk')}, sort_keys=True)   # the model's inputs only, t included (v29; the peak fit is post-model)\n"),
    # 9. the report
    ("                                   run_uplift=dict(ufrac=fjd_cfg['ufrac'], v27_run_uplift_m_p10_p50_p90=u_run28), signature=fjd_sig)\n",
     "                                   run_uplift=dict(ufrac=fjd_cfg['ufrac'], v27_run_uplift_m_p10_p50_p90=u_run28), fjord_time_v29=t29, signature=fjd_sig)\n"),
    ("            s_ = s_ + fjd_sig     # v28: a tile holding a fjord cell the detail changed re-rolls (the rest keep v27's signature)\n",
     "            s_ = s_ + fjd_sig     # v28/v29: a tile holding a fjord cell (or a plateau stamp on its clock) the detail changed re-rolls (the rest keep v27's signature)\n"),
]


def build(text):
    for old, new in REPL:
        n = text.count(old)
        assert n == 1, f"anchor occurs {n} times: {old[:70]!r}"
        text = text.replace(old, new, 1)
    idx = text.find(HEAD_OLD)                       # the head docstring: its opening quotes must be at the head
    assert 0 <= idx < 200, "head docstring anchor not at the head"
    return text[:idx] + HEAD_NEW + text[idx + len(HEAD_OLD):]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default=str(SCRIPTS / "l3_mountain_lem_v28.py"))
    ap.add_argument("--out", default=str(SCRIPTS / "l3_mountain_lem_v29.py"))
    a = ap.parse_args()
    src = Path(a.src); out = Path(a.out)
    assert src.exists(), src
    if out.exists():
        raise SystemExit(f"REFUSED: {out} exists")
    text = src.read_text(encoding="utf-8")
    assert text.startswith("#!/usr/bin/env python3\n\"\"\"\n"), "unexpected head"
    assert "fjd_cfg" in text and "'|fd28:'" in text and "fd29" not in text, "the source is not v28 (no fjd_cfg / |fd28:, or already v29)"
    out_text = build(text)
    compile(out_text, str(out), "exec")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(out_text, encoding="utf-8", newline="\n")
    print(f"wrote {out} from {src}")


if __name__ == "__main__":
    main()
