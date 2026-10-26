#!/usr/bin/env python3
# REUSE CHECK: inventory, registry, R135, S13 handoff, and Stage D v54 were read.
# Stage D already owns plateau-lone starts, tile signatures and ceiling gates.
# Extend that line for the per-cell cone bound; no second terrain producer.
"""Parent-pinned opt-in local-ceiling bound for Stage D plateau-lone cones."""

import hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
SOURCE = HERE / "l3_mountain_lem_v54.py"
TARGET = HERE / "l3_mountain_lem_v55.py"
EXPECTED = "37a2f7158112d08bf0be569bccc4d2a9003e77ac775da6d21b4d9d906c205ef2"


def replace_once(body, old, new):
    if body.count(old) != 1:
        raise SystemExit(f"REFUSED v55: expected one patch point, found {body.count(old)}: {old[:80]!r}")
    return body.replace(old, new, 1)


def main():
    raw = SOURCE.read_bytes()
    if hashlib.sha256(raw).hexdigest() != EXPECTED:
        raise SystemExit("REFUSED v55: parent hash changed")
    if TARGET.exists():
        raise SystemExit("REFUSED v55: target already exists")
    body = raw.decode("utf-8").replace("\r\n", "\n")
    body = replace_once(body, "#!/usr/bin/env python3\n",
        "#!/usr/bin/env python3\n"
        "# REUSE CHECK: Stage D v54 owns the plateau-lone cone and tile contracts.\n"
        "# v55 bounds that cone to each cell's approved local ceiling, opt-in.\n")
    body = replace_once(body,
        '    ap.add_argument("--lone-prominence-mode", choices=("auto", "lower"), default="auto", help="v19: auto = raise the lone (lower the upland only where a tier cap prevents it); lower = keep the lone, lower the upland")\n',
        '    ap.add_argument("--lone-prominence-mode", choices=("auto", "lower"), default="auto", help="v19: auto = raise the lone (lower the upland only where a tier cap prevents it); lower = keep the lone, lower the upland")\n'
        '    ap.add_argument("--lone-cone-local-ceiling", action="store_true", help="v55: cap plateau-lone cone start at each cell local ceiling (off = v54 bit-exact)")\n')
    body = replace_once(body,
        '    zs = F["z_start"][sw].astype(np.float32); ceil = F["ceiling"][sw].astype(np.float64)\n',
        '    zs = F["z_start"][sw].astype(np.float32); ceil = F["ceiling"][sw].astype(np.float64)\n'
        '    lcc_aff55 = None  # v55: only actual prepared-start changes affect tile signatures\n')
    body = replace_once(body,
        '                        cone_ = bg_ + shp_ * np.maximum(tg_ - 1.0 - bg_, 0.0)\n'
        '                        zsub_ = zs[sll_]\n'
        '                        zsub_[mm_] = np.maximum(zsub_[mm_], cone_[mm_]).astype(np.float32)\n',
        '                        cone_ = bg_ + shp_ * np.maximum(tg_ - 1.0 - bg_, 0.0)\n'
        '                        zsub_ = zs[sll_]\n'
        '                        if a.lone_cone_local_ceiling:  # v55: R135 is local; no global target may override a local ceiling\n'
        '                            c55_ = np.asarray(ceil[sll_], np.float64)\n'
        '                            bounded55_ = np.minimum(cone_, np.where(np.isfinite(c55_), c55_ - 1.0, np.inf))\n'
        '                            changed55_ = mm_ & (np.maximum(zsub_, cone_) > np.maximum(zsub_, bounded55_))\n'
        '                            if changed55_.any():\n'
        '                                if lcc_aff55 is None:\n'
        '                                    lcc_aff55 = np.zeros((H, W), bool)\n'
        '                                lcc_aff55[sll_] |= changed55_\n'
        '                            cone_ = bounded55_\n'
        '                        zsub_[mm_] = np.maximum(zsub_[mm_], cone_[mm_]).astype(np.float32)\n')
    body = replace_once(body,
        "    hh_rep = None; hh_groups = set(); hh_excl = None; hh_uaff = None; hh_sig = ''     # v32 (R106-1, --hill-headroom)\n",
        '    lcc_rep55 = None\n'
        '    if a.lone_cone_local_ceiling:\n'
        '        c55_mask = (cls == 5) & dom & ~prot & np.isfinite(ceil)\n'
        '        c55_excess = zs[c55_mask].astype(np.float64) - ceil[c55_mask]\n'
        '        n55_bad = int((c55_excess > 1e-3).sum())  # float32 height/ceiling working precision: 1 mm\n'
        '        if n55_bad:\n'
        '            raise SystemExit(f"REFUSED v55: {n55_bad} lone prepared-start cells exceed local ceiling")\n'
        '        lcc_rep55 = dict(enabled=True, inspected_cells=int(c55_mask.sum()),\n'
        '                         changed_start_cells=int(lcc_aff55.sum()) if lcc_aff55 is not None else 0,\n'
        '                         ceiling_excess_cells=0, tolerance_m=0.001)\n'
        "    hh_rep = None; hh_groups = set(); hh_excl = None; hh_uaff = None; hh_sig = ''     # v32 (R106-1, --hill-headroom)\n")
    body = replace_once(body,
        "    if a.prefix_steps is not None:\n        sig += f'|prefix53:{a.prefix_steps}:incomplete'\n",
        "    if a.prefix_steps is not None:\n        sig += f'|prefix53:{a.prefix_steps}:incomplete'\n"
        "    # v55 appends its signature only on a tile whose prepared-start input changed.\n")
    body = replace_once(body,
        '        if iso33_plan[ti_][\'axis\']:\n            s_ = s_ + iso33_plan[ti_][\'sig\']',
        '        if lcc_aff55 is not None and lcc_aff55[y0_:y1_, x0_:x1_].any():\n'
        "            s_ = s_ + '|lcc55:local'\n"
        '        if iso33_plan[ti_][\'axis\']:\n            s_ = s_ + iso33_plan[ti_][\'sig\']')
    body = replace_once(body,
        'lone_prominence_v19=lp_rep, soft_ceiling_v13=knee_rep,',
        "lone_prominence_v19=lp_rep, **({'lone_cone_local_ceiling_v55': lcc_rep55} if lcc_rep55 is not None else {}), soft_ceiling_v13=knee_rep,")
    TARGET.write_text(body, encoding="utf-8", newline="\n")
    print(TARGET, hashlib.sha256(TARGET.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
