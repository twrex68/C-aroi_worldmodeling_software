#!/usr/bin/env python3
"""make_world_island_outline_v2.py -- l3_world_island_outline_v2 = v1 + the v3 task's fixes (Agent K, 2026-10-01; PROPOSED):

  * `--feather-core {v3,v4}` (the feather fix): default v3 = the production core (cearoi_shore_feather_v3, the one
    l3_shoreline_feather_v4 calls); v4 = cearoi_shore_feather_v4.feather (the same field, octaves, seeds and topology
    rounds, the thin-feature holds kept only at true necks: the core l3_lake_lobe_v1 / v2 use). The octave noise stays
    v3's (SF.octave_noise), so `--feather-core v4` reproduces Agent K's k40 variant V2 (core v4, 4 px floor) exactly;
  * R109 / ADQ-155 ("Accepted, bay with narrow inlet"): Titha's V is a sea BAY joined to the NW bay by a NARROW INLET --
    one channel INLET_W_KM (3 km: 3 cells; the integrator's reading 2-5 km) wide is opened through the brush-overlap
    seam at the narrowest land crossing between the V water and the open ocean (the V cell nearest the ocean and its
    nearest ocean cell); the channel cells are HELD through the Stage G feather (the core's caller hold), so the inlet
    survives it; the bay is sea at 0 m;
  * R109 / ADQ-158 ("add a few bays, otherwise accepted"): a few INWARD bays on the two completed coasts -- 2-3 on
    W-ISL-02's south edge, 1-2 on W-ISL-06's east edge: d(u) -> d(u) (1 - w) + (-depth + f(u)) w, w = (1 - t^2)^1.5 a
    smooth bell (a rounded floor, no straight stretch; half-width U(0.08, 0.12) L), f the completion's octaves at RMS
    0.02 L (the bay's own pen-and-fractal shore), depth U(0.02, 0.05) L inward of the straight line, centres U(0.15, 0.85) L
    at least 0.26 L apart, inside R107-2's 30% envelope (|d| <= 0.30 L); seeds (20260918, <slug>,
    "adq158_bays_v1", "bays").
Without the R109 flags (--no-inlet --no-bays) and with --feather-core v3 the output is v1's, bit-exact.

    python make_world_island_outline_v2.py --src <l3_world_island_outline_v1.py> --out <l3_world_island_outline_v2.py> [--check]
"""
import argparse
import hashlib
from pathlib import Path

HEAD_OLD = "PROPOSED producer, not yet tracked). R107 batch 23 applied:\n"
HEAD_NEW = ("PROPOSED producer, not yet tracked). R107 batch 23 applied:\n"
            "v2 (Agent K, 2026-10-01): R109 batch 25 -- ADQ-155 the V a sea bay with a 3-km inlet opened at the narrowest seam\n"
            "crossing and held through the feather; ADQ-158 2-3 / 1-2 inward bays on the W-ISL-02 / W-ISL-06 completed coasts;\n"
            "--feather-core v4 (the feather fix: thin holds at true necks only). --no-inlet --no-bays --feather-core v3 == v1.\n")

BAYS_CONST = ("COMPLETION_SHARE = 0.30                             # R107-2\n")
BAYS_CONST_NEW = ("COMPLETION_SHARE = 0.30                             # R107-2\n"
                  "BAYS = {\"w_isl_02\": (2, 3), \"w_isl_06\": (1, 2)}      # v2 (R109 / ADQ-158): inward bays on the completed edges (min, max)\n"
                  "BAY_HW, BAY_DEPTH, BAY_SEP = (0.08, 0.12), (0.02, 0.05), 0.26   # x L: half-width, depth inward of the line, centre spacing\n"
                  "BAY_P, BAY_FRAC = 1.5, 0.02                         # the bay window (1 - t^2)^1.5 (rounded floor); its fractal shore RMS x L\n"
                  "INLET_W_KM = 3.0                                    # v2 (R109 / ADQ-155): the V's inlet width (the reading: 2-5 km)\n"
                  "BAYS_ON = True\n")

BAY_CODE_OLD = ("    d[0] = d[-1] = 0.0\n"
                "    rec = dict(L_km=round(L, 2), cap_km=round(cap, 2), bulge_km=round(b, 2), closure_p=CLOSURE_P, lobes=lob_rec,\n")
BAY_CODE_NEW = ("    d[0] = d[-1] = 0.0\n"
                "    bays = []\n"
                "    if BAYS_ON and slug in BAYS:                   # v2 (R109 / ADQ-158): a few INWARD bays, in the drawn blobs' rounded style\n"
                "        rb = SS.rng(SEED, slug, \"adq158_bays_v1\", \"bays\")\n"
                "        nbay = int(rb.integers(BAYS[slug][0], BAYS[slug][1] + 1))\n"
                "        cs = []\n"
                "        for _ in range(400):\n"
                "            if len(cs) == nbay:\n"
                "                break\n"
                "            c = float(rb.uniform(0.15, 0.85))\n"
                "            if all(abs(c - c2) >= BAY_SEP for c2 in cs):\n"
                "                cs.append(c)\n"
                "        bfr = np.zeros_like(s)                    # the bays' fractal: the completion's octaves (L/4 .. 4 km), RMS BAY_FRAC L\n"
                "        rfb = SS.rng(SEED, slug, \"adq158_bays_v1\", \"fractal\")\n"
                "        lam_ = L / 4.0\n"
                "        while lam_ >= SF.LAM_MIN_PX * 1.0 - 1e-9:\n"
                "            g_ = ndimage.gaussian_filter1d(rfb.standard_normal(s.size), lam_ / 4.0 / ds, mode=\"reflect\")\n"
                "            if float(g_.std()) > 0:\n"
                "                bfr += (lam_ / (L / 4.0)) ** SF.SPEC_EXP * g_ / float(g_.std())\n"
                "            lam_ /= 2.0\n"
                "        bfr = bfr / (float(bfr.std()) or 1.0) * BAY_FRAC * L\n"
                "        for c in sorted(cs):\n"
                "            hw = float(rb.uniform(*BAY_HW)); dep = float(rb.uniform(*BAY_DEPTH)) * L\n"
                "            t = np.clip((u - c) / hw, -1, 1)\n"
                "            wgt = np.clip(1.0 - t * t, 0.0, 1.0) ** BAY_P      # a smooth bell: a ROUNDED floor (parabolic at the centre), no flat\n"
                "            d0c = float(np.interp(c, u, d))\n"
                "            d = d * (1.0 - wgt) + (-dep + bfr) * wgt          # the bay's own fractal shore (no straight floor)\n"
                "            bays.append(dict(centre_u=round(c, 3), centre_km=round(c * L, 1), half_width_km=round(hw * L, 1), depth_inward_of_line_km=round(dep, 1),\n"
                "                             depth_below_completed_coast_km=round(d0c + dep, 1)))\n"
                "        d = np.maximum(d, -cap)\n"
                "        d[0] = d[-1] = 0.0\n"
                "    rec = dict(L_km=round(L, 2), cap_km=round(cap, 2), bulge_km=round(b, 2), closure_p=CLOSURE_P, lobes=lob_rec, bays=bays,\n")

INLET_OLD = "    # 3 (+R107-3): the sub-lobes\n"
INLET_NEW = ("    # v2 (R109 / ADQ-155): Titha's V is a sea BAY joined to the NW bay by a NARROW INLET -- one channel INLET_W_KM wide\n"
             "    # through the brush-overlap seam at the narrowest land crossing between the V water and the open ocean; held in the feather\n"
             "    chan = np.zeros((H, W), bool)\n"
             "    vbay = np.zeros((H, W), bool)\n"
             "    inlet = None\n"
             "    if INLET_ON and (island == 1).any():\n"
             "        water = island == 0\n"
             "        wl, nwl = ndimage.label(water, S8)\n"
             "        sizes = np.bincount(wl.ravel(), weights=np.repeat(area_r[:, None], W, 1).ravel(), minlength=nwl + 1)\n"
             "        ocean_id = int(np.argmax(sizes[1:]) + 1)\n"
             "        cand = []\n"
             "        for k in range(1, nwl + 1):\n"
             "            if k == ocean_id or sizes[k] < POND_FILL_KM2:\n"
             "                continue\n"
             "            mk = wl == k\n"
             "            own = np.unique(island[ndimage.binary_dilation(mk, S8) & ~mk])\n"
             "            if set(own[own > 0].tolist()) == {1}:\n"
             "                cand.append((float(sizes[k]), k))\n"
             "        if cand:\n"
             "            vk = max(cand)[1]\n"
             "            vm = wl == vk\n"
             "            vbay = vm.copy()\n"
             "            oc = wl == ocean_id\n"
             "            d_oc, (oy, ox) = ndimage.distance_transform_edt(~oc, sampling=(my, mx), return_indices=True)\n"
             "            vy, vx = np.nonzero(vm)\n"
             "            k0 = int(np.argmin(d_oc[vy, vx]))\n"
             "            p0 = np.array([vy[k0], vx[k0]], float); p1 = np.array([oy[vy[k0], vx[k0]], ox[vy[k0], vx[k0]]], float)\n"
             "            a0, a1 = int(min(p0[0], p1[0])) - 6, int(max(p0[0], p1[0])) + 7\n"
             "            b0, b1 = int(min(p0[1], p1[1])) - 6, int(max(p0[1], p1[1])) + 7\n"
             "            Yc, Xc = np.mgrid[a0:a1, b0:b1].astype(np.float64)\n"
             "            vv = (p1 - p0) * np.array([my, mx]); Lseg = float(np.hypot(*vv))\n"
             "            qy, qx = (Yc - p0[0]) * my, (Xc - p0[1]) * mx\n"
             "            tt = np.clip((qy * vv[0] + qx * vv[1]) / max(Lseg ** 2, 1e-9), 0.0, 1.0)\n"
             "            dperp = np.hypot(qy - tt * vv[0], qx - tt * vv[1])\n"
             "            sub = (dperp <= INLET_W_KM / 2.0)\n"
             "            chan[a0:a1, b0:b1] = sub\n"
             "            chan &= (island == 1) | vm | oc\n"
             "            cut = chan & (island == 1)\n"
             "            island[cut] = 0\n"
             "            pm = 0.5 * (p0 + p1)\n"
             "            inlet = dict(reading='R109 / ADQ-155: a sea bay joined to the NW bay by a narrow inlet; width = INLET_W_KM (the integrator reading 2-5 km)',\n"
             "                         width_km=INLET_W_KM, crossing_km=round(Lseg, 2), cells_opened=int(cut.sum()), channel_cells=int(chan.sum()),\n"
             "                         centre_latlon=[round(float(lat_r[int(round(pm[0]))]), 4), round(float(lon_c[int(round(pm[1]))]), 4)],\n"
             "                         bay_km2=round(float(sizes[vk]), 1), bay_end_latlon=[round(float(lat_r[int(p0[0])]), 4), round(float(lon_c[int(p0[1])]), 4)],\n"
             "                         ocean_end_latlon=[round(float(lat_r[int(p1[0])]), 4), round(float(lon_c[int(p1[1])]), 4)],\n"
             "                         held_in_feather=True, bay_cell=[int(vy[k0]), int(vx[k0])])\n"
             "            print('v2 inlet (ADQ-155):', inlet, flush=True)\n"
             "    # 3 (+R107-3): the sub-lobes\n")

REPL = [
    ("import cearoi_shore_feather_v3 as SF  # noqa: E402   (the core l3_shoreline_feather_v4 uses)\n",
     "import cearoi_shore_feather_v3 as SF  # noqa: E402   (the core l3_shoreline_feather_v4 uses)\n"
     "import cearoi_shore_feather_v4 as SF4  # noqa: E402   (v2: --feather-core v4, the neck-only thin holds)\n"),
    (BAYS_CONST, BAYS_CONST_NEW + "INLET_ON = True\n"),
    (BAY_CODE_OLD, BAY_CODE_NEW),
    ("    ap.add_argument(\"--no-feather\", action=\"store_true\")\n",
     "    ap.add_argument(\"--no-feather\", action=\"store_true\")\n"
     "    ap.add_argument(\"--feather-core\", choices=(\"v3\", \"v4\"), default=\"v3\", help=\"v2: the Stage G feather core (v3 = v1, the production core; v4 = the neck-only thin holds)\")\n"
     "    ap.add_argument(\"--no-inlet\", action=\"store_true\", help=\"v2: no ADQ-155 inlet (v1's enclosed V)\")\n"
     "    ap.add_argument(\"--no-bays\", action=\"store_true\", help=\"v2: no ADQ-158 inward bays (v1's completions)\")\n"),
    ("    a = ap.parse_args()\n    out = Path(a.out)\n",
     "    a = ap.parse_args()\n"
     "    global BAYS_ON, INLET_ON\n"
     "    BAYS_ON, INLET_ON = not a.no_bays, not a.no_inlet\n"
     "    out = Path(a.out)\n"),
    (INLET_OLD, INLET_NEW),
    ("        hold = np.zeros((H, W), bool)\n",
     "        hold = chan.copy()                          # v2: the ADQ-155 inlet is held through the feather (v1: no hold)\n"),
    ("        new_body, frep = SF.feather(body, hold, noise, (my, mx), A_RMS, A_PEAK, log=lambda s: print(s, flush=True))\n",
     "        new_body, frep = (SF4 if a.feather_core == \"v4\" else SF).feather(body, hold, noise, (my, mx), A_RMS, A_PEAK, log=lambda s: print(s, flush=True))\n"),
    ("core=\"cearoi_shore_feather_v3.feather\",",
     "core=(\"cearoi_shore_feather_v4.feather\" if a.feather_core == \"v4\" else \"cearoi_shore_feather_v3.feather\"),"),
    ("               completions=comp_rep, feather=feather_rep, islands=tab, carried_records=carried,\n",
     "               completions=comp_rep, feather=feather_rep, islands=tab, carried_records=carried,\n"
     "               inlet_v2=inlet_report(inlet, vbay, post, reef_coast, sea_p, chan, my, mx, sst, lat_r, lon_c), options_v2=dict(feather_core=a.feather_core, inlet=INLET_ON, bays=BAYS_ON),\n"),
    ("def main():\n",
     "def inlet_report(inlet, vbay, post, reef_coast, sea_p, chan, my, mx, sst, lat_r, lon_c):\n"
     "    \"\"\"v2: the inlet after the feather -- still open (the bay cell joined to the open ocean), the channel's water cells;\n"
     "    the bay's shore in the reef record (rule A at its cells; Titha's reef code 3 = the authored NW bay box, which the V\n"
     "    opens off, 2 = not reefed).\"\"\"\n"
     "    if inlet is None:\n"
     "        return None\n"
     "    r = dict(inlet)\n"
     "    by, bx = r.pop(\"bay_cell\")\n"
     "    r[\"open_after_feather\"] = bool(sea_p[by, bx])\n"
     "    cw = chan & (post == 0)\n"
     "    r[\"channel_cells_water_after_feather\"] = int(cw.sum())\n"
     "    zone_ = ndimage.binary_dilation(vbay | chan, S8, 2)\n"
     "    ys, xs = np.nonzero(zone_ & (reef_coast > 0))\n"
     "    if ys.size:\n"
     "        ok, tw, _ = sst.eligible(lat_r[ys], lon_c[xs], rule=\"A\")\n"
     "        codes, cnt = np.unique(reef_coast[ys, xs], return_counts=True)\n"
     "        r[\"bay_shore\"] = dict(reef_cells=int(ys.size), codes={int(c_): int(n_) for c_, n_ in zip(codes, cnt)},\n"
     "                              rule_A_eligible_share=round(float(ok.mean()), 4), T_winter_C=[round(float(tw.min()), 2), round(float(tw.max()), 2)],\n"
     "                              note=\"code 3 = inside Titha's authored NW-bay reef box (R45-5), 2 = outside it; rule A decides eligibility (R109 / ADQ-156)\")\n"
     "    return r\n\n\n"
     "def main():\n"),
]


def build(text):
    for old, new in REPL + [(HEAD_OLD, HEAD_NEW)]:
        n = text.count(old)
        assert n == 1, f"anchor occurs {n} times: {old[:90]!r}"
        text = text.replace(old, new, 1)
    text = text.replace("l3_world_island_outline_v1.py -- Stage H", "l3_world_island_outline_v2.py -- Stage H", 1)
    return text


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    src, out = Path(a.src), Path(a.out)
    raw = src.read_bytes()
    nl = "\r\n" if b"\r\n" in raw else "\n"
    text = src.read_text(encoding="utf-8")
    assert "def main():" in text and "SF4" not in text, "the source is not outline v1"
    out_text = build(text)
    compile(out_text, str(out), "exec")
    if a.check:
        same = out.exists() and out.read_text(encoding="utf-8") == out_text
        print("identical" if same else "DIFFERS", out)
        raise SystemExit(0 if same else 1)
    if out.exists():
        raise SystemExit(f"REFUSED: {out} exists")
    out.write_text(out_text, encoding="utf-8", newline=nl)
    print("wrote", out, "src sha256", hashlib.sha256(raw).hexdigest(), "out sha256", hashlib.sha256(out.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
