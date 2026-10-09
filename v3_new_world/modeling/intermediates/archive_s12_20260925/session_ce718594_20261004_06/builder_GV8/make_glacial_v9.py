"""builder_GV8 patcher: l3_glacial_v8.py -> l3_glacial_v9.py (chain v7->v8->v9). Implements the coordinator's
completion round on top of the v8 datum fix:
  1. per-station depth_m (interpolated like width_km) when present, receiving mode only;
  2. sculpt-domain admission for a receiving-datum feature's OWN shore-fringe/below-water corridor;
  3. a [PROPOSED] OFF-by-default authored_floor_zone_km mouth-zone rcap-override flag;
  5. control_carve_report.json schema bump v2 -> v3.
(item 4, the migration sample, is a separate analysis script, not a producer change.)

Asserted-unique str.replace edits only, same patcher discipline as make_glacial_v8.py. Verifies l3_glacial_v8.py's
own sha256 before patching (this workspace's own prior deliverable, not the installed scripts/ tree).
"""
import hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE / "l3_glacial_v8.py"
DST = HERE / "l3_glacial_v9.py"
EXPECT_SHA256 = "33602419feeda9011c6719e82bd5a4869d9588523c666a73e4a812d65fb0d3fb"


def unique_replace(text, old, new, label):
    n = text.count(old)
    if n != 1:
        raise AssertionError(f"anchor {label!r} occurs {n} times (expected exactly 1)")
    return text.replace(old, new, 1)


def main():
    src_bytes = SRC.read_bytes()
    got = hashlib.sha256(src_bytes).hexdigest()
    if got != EXPECT_SHA256:
        raise AssertionError(f"l3_glacial_v8.py sha256 changed: got {got}, expected {EXPECT_SHA256} -- STOP, re-read before patching")
    text = src_bytes.decode("utf-8")  # v8 was written out LF-only by make_glacial_v8.py -- no CRLF normalization needed

    # ---- edit 1: docstring header ----
    v9_header = (
        'l3_glacial_v9.py (2026-10-06, builder_GV8; the coordinator\'s completion round on v8 -- flags 1/2/3 from the v8\n'
        'report, addressed together) -- v8 + three further opt-ins, all gated behind "datum": "receiving" (a feature\n'
        'with no "datum" field, or "datum": "design", is UNCHANGED from v8/v7 in every one of these three):\n'
        '(1) PER-STATION DEPTH: a station may now carry an optional "depth_m" alongside its existing "width_km". When\n'
        'EVERY station of a receiving-datum feature carries "depth_m", the absolute floor target is interpolated per\n'
        'dense point EXACTLY like width (np.interp on frac): ftarget = receiving_level_m - depth_dense, replacing v8\'s\n'
        'single feature-wide scalar. A feature missing any station depth_m keeps v8\'s scalar behaviour exactly\n'
        '(floor_depth_m_below_local_upland, constant). The backgrade itself (R136-2: 5 m per 8-15 km) is NOT computed\n'
        'here -- it is a control-authoring concern (see builder_GV8/build_controls.py for how the acceptance/migration\n'
        'fixtures\' station depth_m values were derived from each feature\'s own r136_2c.backgrade_rate_m_per_km); this\n'
        'producer only ever interpolates whatever depth_m values the control gives it, the same way it already\n'
        'interpolated width_km.\n'
        '(2) SCULPT-DOMAIN ADMISSION FOR THE CONTROL ONLY: v8 (and v7, v5) require `ctrl_trunk &= sculpt`, the SAME\n'
        'domain used by the native glacial pass -- which routinely excludes a drawn stroke\'s own mouth (the shore/lake\n'
        'surface itself is not Stage-D mountain `dom`), so the authored depth at the mouth can be computed exactly\n'
        '(builder_GV8\'s v8 report showed LP_trunk_771 hitting -35.2 m bit-for-bit) and still never reach the raster.\n'
        'v9 widens the domain used for `ctrl_trunk` ONLY (the native trunk/the rest of `sculpt` is completely\n'
        'untouched) to `sculpt | (ctrl_extra_domain & ~prot & ~lone_top)`, where `ctrl_extra_domain` is built PER\n'
        'RECEIVING-DATUM FEATURE, strictly local to that feature\'s own dense centreline: for every dense point whose\n'
        'baseline zD is at or below `receiving_level_m + mouth_admit_margin_m` ([PROPOSED] control-set key, default\n'
        '5 m -- the "shore fringe"), a disk of that point\'s own interpolated width is stamped into `ctrl_extra_domain`.\n'
        'KEPT exclusions (never overridden): `prot` (frozen/protected cells), `lone_top` (lone summit tops), every\n'
        'OTHER feature\'s geometry (each feature stamps only around its own dense points) and every OTHER water body\n'
        '(the stamp is geometrically local -- a narrow, width-sized disk around points that are already on this one\n'
        'feature\'s own authored stroke, per R136-1\'s shoreline-termination rule -- not a lookup against a lake/sea ID\n'
        'raster, which this scope does not build; flagged as an assumption, not a proof). OVERRIDDEN exclusions\n'
        '(only inside an admitted disk, only for this feature\'s own `ctrl_trunk`): the `dom` / class-8,9 / fjord-\n'
        'district-plain-12 membership tests that `sculpt` otherwise requires.\n'
        '(3) MOUTH-ZONE RCAP OVERRIDE, A [PROPOSED] FLAG, OFF BY DEFAULT: --control-set authored_floor_zone_km=N (0 =\n'
        'off = v8 behaviour exactly). For a trunk_valley feature only, within N km of arc length from its own mouth\n'
        '(frac=0, using the feature\'s own "length_km_measured" if present -- silently inapplicable without it,\n'
        'flagged not forced), `control_rcap x relief10` is replaced by +inf for the floor-target computation alone\n'
        '(both the initial cap and the later monotonicity cap_allow): the authored absolute depth may be reached in\n'
        'full there even where the relief cap would otherwise have bound it. The U-trough WALL PROFILER\n'
        '(`_v7_profile`, below) is completely unchanged -- it only ever consumes whatever floor value it is given, the\n'
        'same way it always has; this flag changes no shape-of-the-walls code, only how deep the floor itself is\n'
        'allowed to go in the authored mouth zone. The integrator/author choose the value (or leave it off) by eye.\n'
        '(5) control_carve_report.json\'s schema bumps to "cearoi_s13_control_carve_report_v3" (the two new additive\n'
        'keys, both omitted when unused exactly like v8\'s datum_summary: "v9_mouth_domain_admitted_px" and nothing\n'
        'else structural changes). NULL PATHS: v9 == v8 == v7 bit-exact on the z/touched arrays whenever --control is\n'
        'omitted, or given with no "datum" field anywhere -- PROVEN, not assumed (see the acceptance report). The\n'
        'control_carve_report.json\'s "schema" string always reads v3 now (an intentional, documented exception to\n'
        'byte-exactness on that one file, per item 5 above), exactly as v8\'s own "producer"/"generation" fields were\n'
        'never claimed byte-identical either.\n'
        'l3_glacial_v8.py (2026-10-05, builder_GV8; R136-2 datum fix, builder_RET Finding B) -- v7 + one opt-in per-feature\n'
    )
    # anchor1b_old is v8's own opening triple-quote + its very first content line -- v9_header must stay INSIDE the
    # same docstring (opened at the top of the file), so it must NOT contain its own closing/opening '"""'; it is
    # inserted between the opening '"""' and v8's first content line, and v8's own (later, untouched) closing '"""'
    # still closes the whole combined docstring.
    anchor1b_old = '"""\nl3_glacial_v8.py (2026-10-05, builder_GV8; R136-2 datum fix, builder_RET Finding B) -- v7 + one opt-in per-feature\n'
    v9_header = '"""\n' + v9_header
    text = unique_replace(text, anchor1b_old, v9_header, "docstring header")

    # ---- edit 2: new control-set keys, parsed alongside control_rcap/mono_max_extra_m ----
    anchor2 = (
        '        control_rcap = float(cset.get("control_rcap", "0.7"))           # v7 item 2: the control-only relief cap\n'
        '        mono_max_extra_m = float(cset.get("mono_max_extra_m", "50"))    # v7 item 3: the monotonicity-correction ceiling\n'
    )
    new2 = (
        '        control_rcap = float(cset.get("control_rcap", "0.7"))           # v7 item 2: the control-only relief cap\n'
        '        mono_max_extra_m = float(cset.get("mono_max_extra_m", "50"))    # v7 item 3: the monotonicity-correction ceiling\n'
        '        authored_floor_zone_km = float(cset.get("authored_floor_zone_km", "0"))   # v9 item 3: [PROPOSED] OFF (0) by default\n'
        '        mouth_admit_margin_m = float(cset.get("mouth_admit_margin_m", "5"))       # v9 item 2: [PROPOSED] shore-fringe margin above receiving_level_m\n'
    )
    text = unique_replace(text, anchor2, new2, "new control-set keys")

    # ---- edit 3: ctrl_extra_domain accumulator, alongside datum_summary ----
    anchor3 = (
        "        datum_summary = {}   # v8: only ever populated for datum='receiving' features -- stays {} (and is\n"
        "                             # therefore omitted below) on every v7-equivalent run, for report byte-exactness\n"
    )
    new3 = (
        "        datum_summary = {}   # v8: only ever populated for datum='receiving' features -- stays {} (and is\n"
        "                             # therefore omitted below) on every v7-equivalent run, for report byte-exactness\n"
        "        ctrl_extra_domain = np.zeros((H, W), bool)   # v9 item 2: additive-only control-domain admission, per receiving-datum feature\n"
    )
    text = unique_replace(text, anchor3, new3, "ctrl_extra_domain init")

    # ---- edit 4: the datum branch -- per-station depth, domain admission, mouth-zone flag; design/unknown branches untouched ----
    anchor4 = (
        '            datum_mode = feat.get("datum", "design")                     # v8: [PROPOSED] per-feature receiving-level datum (R136-2)\n'
        '            if datum_mode == "receiving":\n'
        '                if "receiving_level_m" not in feat:\n'
        '                    raise SystemExit(f"REFUSED: feature {fid!r} has datum=\'receiving\' but no receiving_level_m")\n'
        '                receiving_level_m = float(feat["receiving_level_m"])\n'
        '                ftarget_raw = np.full(n_dense, receiving_level_m - fdepth, np.float64)   # v8: ABSOLUTE target, constant per feature\n'
        '                datum_summary[fid] = dict(mode="receiving", receiving_level_m=receiving_level_m, design_floor_depth_m=fdepth,\n'
        '                                           ftarget_m=round(float(receiving_level_m - fdepth), 1))\n'
        '            elif datum_mode == "design":\n'
        '                receiving_level_m = None\n'
        '                ftarget_raw = upl_here - fdepth                          # v7 behaviour, byte-for-byte unchanged (per dense point, local upland)\n'
        '            else:\n'
        '                raise SystemExit(f"REFUSED: feature {fid!r} has unknown datum={datum_mode!r} (only \'design\'/\'receiving\' are built)")\n'
        '            deep_raw = np.maximum(zD_here - ftarget_raw, 0.0)                     # only ever lowers (per dense point)\n'
        '            cap_here = cap_field[iy_, ix_]\n'
        '            cap_bound_raw = deep_raw > (cap_here + 1e-6)                          # v7 item 2\n'
        '            deep_capped = np.minimum(deep_raw, cap_here)\n'
        '            floor_capped = zD_here - deep_capped\n'
    )
    new4 = (
        '            datum_mode = feat.get("datum", "design")                     # v8: [PROPOSED] per-feature receiving-level datum (R136-2)\n'
        '            in_zone = np.zeros(n_dense, bool)   # v9 item 3: the mouth-zone rcap-override mask, default OFF (stays all-False unless the flag fires)\n'
        '            if datum_mode == "receiving":\n'
        '                if "receiving_level_m" not in feat:\n'
        '                    raise SystemExit(f"REFUSED: feature {fid!r} has datum=\'receiving\' but no receiving_level_m")\n'
        '                receiving_level_m = float(feat["receiving_level_m"])\n'
        '                has_station_depth = all("depth_m" in s_ for s_ in st)    # v9 item 1: [PROPOSED] per-station depth, receiving mode only\n'
        '                if has_station_depth:\n'
        '                    st_d = np.array([s_["depth_m"] for s_ in st], np.float64)\n'
        '                    depth_dense = np.interp(cf, st_frac[order], st_d[order]) * dmax_frac   # v9: interpolated exactly like width\n'
        '                    ftarget_raw = receiving_level_m - depth_dense                          # v9: ABSOLUTE target, now varying per dense point\n'
        '                else:\n'
        '                    ftarget_raw = np.full(n_dense, receiving_level_m - fdepth, np.float64)   # v8: ABSOLUTE target, constant per feature\n'
        '                datum_summary[fid] = dict(mode="receiving", receiving_level_m=receiving_level_m, design_floor_depth_m=fdepth,\n'
        '                                           ftarget_m=round(float(receiving_level_m - fdepth), 1), per_station_depth=bool(has_station_depth))\n'
        '                # ---- v9 item 2: admit THIS feature\'s own shore-fringe/below-water corridor; see the module docstring\n'
        '                # for exactly which `sculpt` exclusions this overrides and which it keeps.\n'
        '                admit_here = zD_here <= (receiving_level_m + mouth_admit_margin_m)\n'
        '                if admit_here.any():\n'
        '                    Yg_a, Xg_a = np.indices((H, W))\n'
        '                    for k_ in np.nonzero(admit_here)[0]:\n'
        '                        ry_, rx_ = float(gyy_l[iy_[k_], ix_[k_]]), float(gxx_l[iy_[k_], ix_[k_]])\n'
        '                        rk_ = max(float(w_dense[k_]), 0.1)\n'
        '                        rp_ = int(np.ceil(rk_ / min(ry_, rx_))) + 1\n'
        '                        ya_, yb_ = max(0, iy_[k_] - rp_), min(H, iy_[k_] + rp_ + 1)\n'
        '                        xa_, xb_ = max(0, ix_[k_] - rp_), min(W, ix_[k_] + rp_ + 1)\n'
        '                        dloc = np.hypot((Yg_a[ya_:yb_, xa_:xb_] - iy_[k_]) * ry_, (Xg_a[ya_:yb_, xa_:xb_] - ix_[k_]) * rx_)\n'
        '                        ctrl_extra_domain[ya_:yb_, xa_:xb_] |= dloc <= rk_\n'
        '                    del Yg_a, Xg_a\n'
        '                # ---- v9 item 3: [PROPOSED] OFF by default; see the module docstring.\n'
        '                if authored_floor_zone_km > 0 and kind == "trunk_valley":\n'
        '                    total_km = feat.get("length_km_measured")\n'
        '                    if total_km:\n'
        '                        in_zone = (cf * float(total_km)) <= authored_floor_zone_km\n'
        '            elif datum_mode == "design":\n'
        '                receiving_level_m = None\n'
        '                ftarget_raw = upl_here - fdepth                          # v7 behaviour, byte-for-byte unchanged (per dense point, local upland)\n'
        '            else:\n'
        '                raise SystemExit(f"REFUSED: feature {fid!r} has unknown datum={datum_mode!r} (only \'design\'/\'receiving\' are built)")\n'
        '            deep_raw = np.maximum(zD_here - ftarget_raw, 0.0)                     # only ever lowers (per dense point)\n'
        '            cap_here = cap_field[iy_, ix_]\n'
        '            cap_bound_raw = deep_raw > (cap_here + 1e-6)                          # v7 item 2\n'
        '            cap_here_eff = np.where(in_zone, np.inf, cap_here)                    # v9 item 3: mouth-zone override (walls unaffected downstream)\n'
        '            deep_capped = np.minimum(deep_raw, cap_here_eff)\n'
        '            floor_capped = zD_here - deep_capped\n'
    )
    text = unique_replace(text, anchor4, new4, "datum branch (depth/admission/zone)")

    # ---- edit 4b: the monotonicity stage's OWN cap (cap_allow) must also be exempted in the mouth zone, or it
    # silently re-clips what edit 4's cap_here_eff just freed -- both capping stages are "rcap" per the brief.
    anchor4b = '            cap_allow = cap_here + mono_max_extra_m\n'
    new4b = '            cap_allow = cap_here_eff + mono_max_extra_m   # v9 item 3: use the SAME zone-aware cap as the initial capping stage\n'
    text = unique_replace(text, anchor4b, new4b, "mono-stage cap_allow uses cap_here_eff")

    # ---- edit 5: widen the domain used for ctrl_trunk only; report the admitted-pixel count ----
    anchor5 = (
        "        ctrl_trunk &= sculpt   # v5's own rules: confined to the sculpt domain (protect/lone/outside-domain already excluded there)\n"
    )
    new5 = (
        "        sculpt_ctrl = sculpt | (ctrl_extra_domain & ~prot & ~lone_top)   # v9 item 2: control-only widened domain (additive; never overrides protect/lone-top)\n"
        "        ctrl_trunk &= sculpt_ctrl\n"
    )
    text = unique_replace(text, anchor5, new5, "widen ctrl_trunk domain")

    # ---- edit 6: schema bump + the new admitted-pixel report key (additive, omitted when zero) ----
    anchor6 = (
        '        v7ctrl = dict(\n'
        '            schema="cearoi_s13_control_carve_report_v2",\n'
    )
    new6 = (
        '        v7ctrl = dict(\n'
        '            schema="cearoi_s13_control_carve_report_v3",\n'
    )
    text = unique_replace(text, anchor6, new6, "schema bump")

    anchor6b = (
        '        if datum_summary:          # v8: additive-only -- omitted entirely when no feature used receiving datum\n'
        '            v7ctrl["datum_summary"] = datum_summary\n'
    )
    new6b = (
        '        if datum_summary:          # v8: additive-only -- omitted entirely when no feature used receiving datum\n'
        '            v7ctrl["datum_summary"] = datum_summary\n'
        '        v9_admit_px = int((ctrl_extra_domain & ~prot & ~lone_top & ~sculpt).sum())   # v9 item 2: additive-only -- omitted when 0\n'
        '        if v9_admit_px:\n'
        '            v7ctrl["v9_mouth_domain_admitted_px"] = v9_admit_px\n'
    )
    text = unique_replace(text, anchor6b, new6b, "admitted-pixel report key")

    DST.write_text(text, encoding="utf-8", newline="\n")
    out_sha = hashlib.sha256(DST.read_bytes()).hexdigest()
    print("v8 sha256:", got)
    print("v9 sha256:", out_sha)
    print("v9 written to:", DST)


if __name__ == "__main__":
    main()
