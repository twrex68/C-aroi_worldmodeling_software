"""Agent K: the REEF PROPOSAL (R107-12) -- the islands of the Eversummser (spelled "Eversummser Islands" in the author's
CSV / gazetteer), Solis, Kyvan, Isles of Fain and Farhold chains: per island the coast length, the reef-eligible coast
under rule A (T_winter >= 18 C, cearoi_reef_rule_v1; rule B, annual SST 23-29 C, reported beside it), the coast lost to
the river-mouth rule (L8 pass-2 discharge), and the proposed reef type (Darwin's sequence by the island's age reading).
A FEATURE RECORD for the marine stage -- no heights, no bathymetry. Read-only on the project.

Islands: the gazetteer v3 named groups (island_gazetteer_authored_v3.json) through the island inventory v2's matches
(sheet, body label on the inventory's own partition v17d and labelling); the Farhold world islands from the Stage H
outline run (group frame, the feathered coast).
    python k32_reef_proposal.py <outline run dir> <frames dir> <plates dir>"""
import json
import os
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

PROJECT = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
os.environ.setdefault("CEAROI_PROJECT", str(PROJECT))
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT / "v3_new_world/modeling/scripts"))
sys.path.insert(0, str(HERE / "install"))
import cearoi_s12_sheet_geom_v1 as SG1  # noqa: E402
import cearoi_reef_rule_v1 as RR  # noqa: E402

RUN, FRAMES, PL = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
PL.mkdir(parents=True, exist_ok=True)
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
INV = json.loads((RF / "island_inventory_20260926_v2/inventory.json").read_text(encoding="utf-8"))
GAZ = json.loads((RF / "island_gazetteer_authored_v3.json").read_text(encoding="utf-8"))
TRK = json.loads((RF / "farhold_track_20260921_v3.json").read_text(encoding="utf-8"))
F = {s: ImageFont.truetype("C:/Windows/Fonts/arial.ttf", s) for s in (11, 12, 13, 14)}
FB = {s: ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", s) for s in (13, 14, 16, 18)}
CHAINS = {"Farhold Islands": "farhold", "Isles of Fain": "fain", "Eversummser Islands": "eversummser", "Kyvan": "kyvan",
          "Solis": "solis"}
S4 = ndimage.generate_binary_structure(2, 1)
S8 = np.ones((3, 3), bool)
TYPE_COL = {"fringing": (40, 170, 90), "fringing+barrier": (30, 120, 200), "barrier": (120, 60, 190),
            "almost-atoll": (200, 60, 150), "none (no eligible coast)": (150, 150, 150), "fringing (authored bay only)": (230, 0, 160)}
gaz_by_id = {it["id"]: it for it in GAZ["islands"]}
trk_by_id = {m["id"]: m for m in TRK["members"]}
limb = {m["id"]: m["along_track_km"] for m in TRK["principal_limb"]["order_outward"]}


def reef_type(chain, gid, area_km2, elig_km):
    if elig_km <= 0:
        return "none (no eligible coast)", "no coast passes the rule"
    if chain == "farhold":
        if gid in limb:
            at = limb[gid]
            if at >= 4000 and (area_km2 or 0) < 10000:
                return "almost-atoll", f"far down the track ({at:,.0f} km along, R45-2): old and subsided, small"
            return "barrier", f"down the track ({at:,.0f} km along, R45-2): older than Mon Alar, subsiding"
        if gid == "LP-ISL-097":
            return "fringing", "listed Farhold but sits in the Fain neighbourhood (farhold_track v3 flag): typed as Fain"
        if gid == "LP-ISL-039":
            return "fringing+barrier", "off-track Farhold member ~1,100 km from Titha: the old-shield distance class (R107-5)"
        return "fringing", "Farhold member without a track position"
    if chain == "fain":
        return "fringing", "a volcanic arc chain (ARC-03, R42-2): young arc islands, fringing reefs"
    return "fringing", "no age reading (non-volcanic chain): fringing by default; barrier segments are a marine-stage option"


def crofton_km(mask, dy, dx):
    m = mask.astype(np.int8)
    return float(np.abs(np.diff(m, axis=0)).sum() * dx + np.abs(np.diff(m, axis=1)).sum() * dy) * np.pi / 4.0


sst = RR.SSTField()
records = {c: [] for c in CHAINS.values()}
panels = {c: [] for c in CHAINS.values()}
mouths_all = {}
rows = [r for r in INV["islands"] if r.get("group") in CHAINS]
by_sheet = {}
for r in rows:
    by_sheet.setdefault(r["sheet"], []).append(r)

for slug, srows in by_sheet.items():
    if slug == "world":
        continue
    part = INV["inputs"]["partitions"][slug]
    P = np.load(RF / part / f"{slug}_partition.npz")
    cls, lake_id = P["cls"], P["lake_id"]
    H, W = cls.shape
    land = ~np.isin(cls, (0, 1, 2, 3)) & (lake_id == 0)
    lab, n = ndimage.label(land, S8)
    sea = np.isin(cls, (0, 1))
    geom = SG1.sheet_geom(slug)
    # river mouths (L8 pass 2): coastal land cells with Q >= Q_MIN, clustered, the max per cluster
    Q = np.load(RF / f"l8_routing_20260924_v16_p2d_{slug}/{slug}_l8.npz")["Q_ann_m3s"]
    coastal = land & ndimage.binary_dilation(sea, S8, iterations=2)
    cand = coastal & (Q >= RR.Q_MIN_M3S)
    cl, ncl = ndimage.label(ndimage.binary_dilation(cand, S8, iterations=3))
    mouths = []
    for k, sl in enumerate(ndimage.find_objects(cl), start=1):
        sub = np.where((cl[sl] == k) & cand[sl], Q[sl], 0.0)
        iy, ix = np.unravel_index(int(np.argmax(sub)), sub.shape)
        y, x = sl[0].start + iy, sl[1].start + ix
        la, lo = geom.latlon(float(y), float(x))
        mouths.append((float(la), float(lo), float(sub.max()), int(y), int(x)))
    del Q
    mouths_all[slug] = mouths
    print(slug, H, W, "mouths >= 1000 m3/s:", len(mouths), flush=True)
    for r in srows:
        chain = CHAINS[r["group"]]
        b = r["body"]
        y0, x0, y1, x1 = r["bbox_yxyx"]
        pad = 40
        sl = (slice(max(0, y0 - pad), min(H, y1 + pad + 1)), slice(max(0, x0 - pad), min(W, x1 + pad + 1)))
        m = lab[sl] == b
        ok_px = int(m.sum()) == int(r["px"])
        cw = ndimage.binary_dilation(m, S4) & sea[sl]
        ys, xs = np.nonzero(cw)
        la, lo = geom.latlon((ys + sl[0].start).astype(np.float64), (xs + sl[1].start).astype(np.float64))
        la, lo = np.asarray(la, np.float64), np.asarray(lo, np.float64)
        okA, tw, ta = sst.eligible(la, lo, "A")
        okB = (ta >= RR.BAND_C[0]) & (ta <= RR.BAND_C[1])
        ex = RR.mouth_excluded(la, lo, [(m_[0], m_[1], m_[2]) for m_ in mouths])
        cy, cx = (y0 + y1) / 2.0, (x0 + x1) / 2.0
        dy, dx = geom.step_at(cy, cx)
        ckm = crofton_km(m, dy, dx)
        n_c = max(len(ys), 1)
        elig_km = ckm * float((okA & ~ex).sum()) / n_c
        gz = gaz_by_id.get(r.get("gazetteer_id"), {})
        typ, why = reef_type(chain, r.get("gazetteer_id"), r.get("area_km2"), elig_km)
        rec = dict(sheet=slug, body=b, label_check=ok_px, gazetteer_id=r.get("gazetteer_id"), name=r.get("name"),
                   group=r["group"], area_km2=r.get("area_km2"), lat=r.get("lat"), lon=r.get("lon"),
                   coast_km=round(ckm, 1), T_winter_C=[round(float(tw.min()), 2), round(float(tw.max()), 2)],
                   SST_annual_C=[round(float(ta.min()), 2), round(float(ta.max()), 2)],
                   share_rule_A=round(float(okA.mean()), 3), share_rule_B=round(float(okB.mean()), 3),
                   share_mouth_excluded=round(float(ex.mean()), 3), eligible_km=round(elig_km, 1),
                   eligible_km_rule_B=round(ckm * float((okB & ~ex).sum()) / n_c, 1), type=typ, type_reason=why,
                   special_geology=gz.get("special_geology"))
        records[chain].append(rec)
        panels[chain].append(dict(slug=slug, sl=(sl[0].start, sl[0].stop, sl[1].start, sl[1].stop), body=b, rec=rec))
    del P, cls, lake_id, land, lab, sea

# ---- the Farhold world islands (the Stage H outline on the group frame)
orep = json.loads((RUN / "report.json").read_text(encoding="utf-8"))
K03 = {b["id"]: b["centroid_art"] for b in json.loads((HERE / "k03_identify.json").read_text(encoding="utf-8"))["bodies"]}
for wid, isl in orep["islands"].items():
    rf_ = isl["reef"]
    if wid == "W-ISL-01":
        typ, why = "fringing (authored bay only)", "Titha (active): the authored NW-bay fringing reef (R45-5, R107-12)"
        elig = rf_["authored_bay_coast_km"]
    else:
        typ, why = rf_["stage"], rf_["stage_note"]
        elig = rf_["eligible_coast_km_rule_A"]
    records["farhold"].append(dict(sheet="world (group frame)", gazetteer_id=wid, name=isl["name"],
                                   lat=K03[wid][0], lon=K03[wid][1],
                                   group="Farhold Islands", area_km2=isl["area_km2_feathered"], coast_km=isl["coast_km_feathered"],
                                   T_winter_C=rf_["T_winter_C"], SST_annual_C=rf_["SST_annual_C"],
                                   share_rule_A=rf_["eligible_share_rule_A"], eligible_km=elig, type=typ, type_reason=why,
                                   share_mouth_excluded=None, note="river mouths pending Stage H routing"))

summary = {}
for chain, recs in records.items():
    tot_c = sum(r["coast_km"] for r in recs); tot_e = sum(r["eligible_km"] for r in recs)
    types = {}
    for r in recs:
        types[r["type"]] = types.get(r["type"], 0) + 1
    summary[chain] = dict(islands=len(recs), coast_km=round(tot_c, 0), eligible_km=round(tot_e, 0),
                          eligible_share=round(tot_e / max(tot_c, 1), 3), types=types,
                          lat_range=[min((r.get("lat") or 0) for r in recs if r.get("lat") is not None) if any(r.get("lat") is not None for r in recs) else None,
                                     max((r.get("lat") or 0) for r in recs if r.get("lat") is not None) if any(r.get("lat") is not None for r in recs) else None],
                          label_checks_ok=sum(1 for r in recs if r.get("label_check")))
    print(chain, summary[chain])
out = dict(rule=dict(A=f"T_winter >= {RR.T_MIN_C} C (Kleypas et al. 1999 coldest-month limit)",
                     B=f"annual SST {RR.BAND_C[0]}-{RR.BAND_C[1]} C (canon reef band)",
                     river=f"no reef within {RR.R0_KM} km x sqrt(Q/1000) of a mouth with Q >= {RR.Q_MIN_M3S:.0f} m3/s (L8 pass 2, p2d)",
                     stages=RR.STAGE, sst=sst.paths),
           summary=summary, islands=records,
           mouths={k: [dict(lat=round(a, 3), lon=round(b_, 3), q_m3s=round(q, 1), r_km=round(float(RR.mouth_radius_km(q)), 1))
                       for a, b_, q, _, _ in v] for k, v in mouths_all.items()})
(HERE / "k32_reef_proposal.json").write_text(json.dumps(out, indent=1, default=float), encoding="utf-8")

# ---- plates, one per chain (panels per sheet)
def sheet_panel(slug, items, max_px=1000):
    part = INV["inputs"]["partitions"][slug]
    P = np.load(RF / part / f"{slug}_partition.npz")
    cls, lake_id = P["cls"], P["lake_id"]
    H, W = cls.shape
    y0 = min(it["sl"][0] for it in items); y1 = max(it["sl"][1] for it in items)
    x0 = min(it["sl"][2] for it in items); x1 = max(it["sl"][3] for it in items)
    padp = 60
    y0, y1, x0, x1 = max(0, y0 - padp), min(H, y1 + padp), max(0, x0 - padp), min(W, x1 + padp)
    st = max(1, int(np.ceil(max(y1 - y0, x1 - x0) / max_px)))
    land = ~np.isin(cls, (0, 1, 2, 3)) & (lake_id == 0)
    lab, _ = ndimage.label(land, S8)
    sea = np.isin(cls, (0, 1))
    W_ = land[y0:y1, x0:x1]
    rgb = np.full(W_.shape + (3,), (205, 226, 240), np.uint8)
    rgb[W_] = (210, 210, 205)
    geom = SG1.sheet_geom(slug)
    for it in items:
        r = it["rec"]
        m = lab[y0:y1, x0:x1] == it["body"]
        rgb[m] = TYPE_COL.get(r["type"], (40, 170, 90))
        cw = ndimage.binary_dilation(m, S4, iterations=max(1, st)) & sea[y0:y1, x0:x1] & ~ndimage.binary_dilation(m, S4, iterations=max(0, st - 1)) \
            if st > 1 else ndimage.binary_dilation(m, S4) & sea[y0:y1, x0:x1]
        ys, xs = np.nonzero(cw)
        la, lo = geom.latlon((ys + y0).astype(np.float64), (xs + x0).astype(np.float64))
        okA, tw, _ = sst.eligible(np.asarray(la), np.asarray(lo), "A")
        ex = RR.mouth_excluded(np.asarray(la), np.asarray(lo), [(m_[0], m_[1], m_[2]) for m_ in mouths_all[slug]])
        col = np.where(ex[:, None], np.array([[220, 30, 30]]), np.where(okA[:, None], np.array([[0, 200, 220]]),
                                                                          np.array([[70, 90, 130]])))
        rgb[ys, xs] = col.astype(np.uint8)
    # T_winter 18 C contour on a coarse lattice
    gy, gx = np.mgrid[0:y1 - y0:8, 0:x1 - x0:8]
    la, lo = geom.latlon((gy + y0).astype(np.float64), (gx + x0).astype(np.float64))
    tw, _ = sst.sample(np.asarray(la), np.asarray(lo))
    above = tw >= RR.T_MIN_C
    edge = above ^ ndimage.binary_erosion(above, border_value=1) if above.any() else above
    sub = rgb[::st, ::st].copy()
    im = Image.fromarray(sub)
    d = ImageDraw.Draw(im)
    ey, ex_ = np.nonzero(edge)
    for y, x in zip(ey, ex_):
        d.rectangle([x * 8 / st - 1, y * 8 / st - 1, x * 8 / st + 1, y * 8 / st + 1], fill=(255, 140, 0))
    for (mla, mlo, q, my, mx) in mouths_all[slug]:
        if y0 <= my < y1 and x0 <= mx < x1:
            r_km = float(RR.mouth_radius_km(q))
            dy, dx = geom.step_at(float(my), float(mx))
            rr = r_km / (0.5 * (dy + dx)) / st
            cx, cy = (mx - x0) / st, (my - y0) / st
            d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline=(220, 30, 30), width=1)
    for it in items:
        r = it["rec"]
        if r.get("name") and r["name"] not in ("Unnamed", None):
            sl = it["sl"]
            cx, cy = ((sl[2] + sl[3]) / 2 - x0) / st, ((sl[0] + sl[1]) / 2 - y0) / st
            d.text((cx + 6, cy - 6), r["name"], font=F[11], fill=(0, 0, 0))
    # north arrow: lat = c0 + cy*y + cx*x on the affine sheet -> north is the image direction (cx, cy)
    _, cy_, cx_ = geom.nt.lat_affine()
    nrm = float(np.hypot(cy_, cx_)) or 1.0
    ax_, ay_ = im.size[0] - 45, 60
    tip = (ax_ + 32 * cx_ / nrm, ay_ + 32 * cy_ / nrm)
    d.line([(ax_, ay_), tip], fill=(0, 0, 0), width=3)
    d.text((tip[0] + 4, tip[1] - 6), "N", font=FB[13], fill=(0, 0, 0))
    km_px = 0.5 * sum(geom.mean_step_km()) * st
    bar = 200 if km_px * im.size[0] > 1500 else 100
    d.line([(10, im.size[1] - 12), (10 + bar / km_px, im.size[1] - 12)], fill=(0, 0, 0), width=3)
    d.text((10, im.size[1] - 30), f"{bar} km", font=F[12], fill=(0, 0, 0))
    del P, cls, lake_id, land, lab, sea
    return im, f"{slug} native frame (rot {SG1.sheet_geom(slug).nt.t['rotation_deg']}°), 1 px = {km_px:.1f} km"


def world_panel():
    z = np.load(RUN / "outline.npz")
    post, rc_ = z["island_post"], z["reef_coast"]
    s = 4
    sub = post[::s, ::s]
    rgb = np.full(sub.shape + (3,), (205, 226, 240), np.uint8)
    cols = {1: TYPE_COL["fringing (authored bay only)"], 2: TYPE_COL["fringing+barrier"], 3: TYPE_COL["fringing+barrier"],
            5: TYPE_COL["barrier"], 6: TYPE_COL["fringing"]}
    for k, c in cols.items():
        rgb[sub == k] = c
    rgb[z["foreign"][::s, ::s]] = (210, 210, 205)
    for code, c in ((1, (0, 200, 220)), (2, (70, 90, 130)), (3, (230, 0, 160))):
        m = ndimage.maximum_filter((rc_ == code).astype(np.uint8), size=4)[::s, ::s] > 0
        rgb[m & (sub == 0)] = c
    im = Image.fromarray(rgb)
    d = ImageDraw.Draw(im)
    for wid, isl in orep["islands"].items():
        iid = int(wid[-2:]) if wid != "W-ISL-03" else 3
        yy, xx = np.nonzero(sub == iid)
        if len(yy):
            d.text((xx.mean() - 30, yy.mean()), f"{wid} {isl['name'][:10]}", font=F[12], fill=(0, 0, 0))
    d.line([(10, im.size[1] - 12), (10 + 200 / s, im.size[1] - 12)], fill=(0, 0, 0), width=3)
    d.text((10, im.size[1] - 30), "200 km", font=F[12], fill=(0, 0, 0))
    return im, "world islands, Stage H group frame (north up), 1 px = 4 km"


TITLES = {"farhold": "Farhold Islands (the hotspot chain, R42-2 / R45-2 / R107-5)", "fain": "Isles of Fain (volcanic arc ARC-03, LP)",
          "eversummser": "Eversummser Islands (AU + LP; the author's spelling 'Eversummser')", "kyvan": "Kyvan (Alturasia)",
          "solis": "Solis (Kethara)"}
def clusters(items, gap_px=1500):
    """group the islands of one sheet into windows: boxes closer than gap_px merge (single linkage)."""
    groups = [[it] for it in items]
    changed = True
    while changed:
        changed = False
        for i in range(len(groups)):
            for j in range(i + 1, len(groups)):
                bi = (min(t["sl"][0] for t in groups[i]), max(t["sl"][1] for t in groups[i]),
                      min(t["sl"][2] for t in groups[i]), max(t["sl"][3] for t in groups[i]))
                bj = (min(t["sl"][0] for t in groups[j]), max(t["sl"][1] for t in groups[j]),
                      min(t["sl"][2] for t in groups[j]), max(t["sl"][3] for t in groups[j]))
                gy = max(0, max(bi[0], bj[0]) - min(bi[1], bj[1]))
                gx = max(0, max(bi[2], bj[2]) - min(bi[3], bj[3]))
                if max(gy, gx) < gap_px:
                    groups[i] += groups[j]; del groups[j]; changed = True
                    break
            if changed:
                break
    return groups


for chain, items in panels.items():
    sheets = sorted(set(it["slug"] for it in items))
    tiles = []
    for sl_ in sheets:
        for grp in clusters([it for it in items if it["slug"] == sl_]):
            tiles.append(sheet_panel(sl_, grp, max_px=900 if (len(sheets) > 1 or len(grp) < len(items)) else 1100))
    if chain == "farhold":
        tiles = [world_panel()] + tiles
    recs = sorted(records[chain], key=lambda r: (-(r.get("area_km2") or 0)))
    lines = [f"{'island':<17s}{'name':<14s}{'km2':>10s}{'lat':>7s}{'Twin C':>12s}{'coast km':>10s}{'elig. km':>10s}  type"]
    for r in recs:
        gid = str(r["gazetteer_id"]).replace("ARISCA_ULTHWAIN", "AU").replace("ALTURASIA", "ALT").replace("KETHARA", "KE")
        lines.append(f"{gid[:16]:<17s}{str(r.get('name') or '')[:13]:<14s}{(r.get('area_km2') or 0):>10,.0f}"
                     f"{(r.get('lat') if r.get('lat') is not None else float('nan')):>7.1f}"
                     f"{r['T_winter_C'][0]:>6.1f}-{r['T_winter_C'][1]:<5.1f}{r['coast_km']:>10,.0f}{r['eligible_km']:>10,.0f}  {r['type']}")
    sm = summary[chain]
    lines.append("")
    lines.append(f"TOTAL {sm['islands']} islands: coast {sm['coast_km']:,.0f} km, eligible {sm['eligible_km']:,.0f} km "
                 f"({100 * sm['eligible_share']:.0f}%); types {sm['types']}")
    tw_ = max(t.size[0] for t, _ in tiles)
    th_ = sum(t.size[1] + 30 for t, _ in tiles)
    lh = 15
    tab_w = 760
    Hp = max(th_ + 120, len(lines) * lh + 160)
    plate = Image.new("RGB", (max(tw_ + tab_w + 40, 1830), Hp), (248, 246, 240))
    dp = ImageDraw.Draw(plate)
    dp.text((10, 8), f"STAGE H v2 REEF PROPOSAL (Agent K, R107-12) — {TITLES[chain]}", font=FB[18], fill=(0, 0, 0))
    dp.text((10, 34), "island colour = proposed reef type: green fringing / blue fringing+barrier / purple barrier / pink "
                      "almost-atoll / magenta Titha's authored bay; coast: cyan eligible (rule A: T_winter >= 18 C), slate "
                      "too cold, red inside a river-mouth exclusion (circles: r = 20 km sqrt(Q/1000), L8 pass 2)", font=F[13], fill=(30, 30, 30))
    dp.text((10, 54), "orange dots = the T_winter 18 C isotherm (pass-2 coupled SST, p2c). A feature record for the marine stage "
                      "(bathymetry), not heights. Types follow Darwin's subsidence sequence by the island's age reading.",
            font=F[13], fill=(30, 30, 30))
    y = 90
    for t, cap in tiles:
        dp.text((10, y), cap, font=F[12], fill=(60, 60, 60))
        plate.paste(t, (10, y + 16))
        y += t.size[1] + 30
    X = tw_ + 30
    y = 90
    for ln in lines:
        dp.text((X, y), ln, font=ImageFont.truetype("C:/Windows/Fonts/consola.ttf", 11), fill=(0, 0, 0))
        y += lh
    p = PL / f"stageH_reef_{chain}_v2.png"
    plate.save(p)
    print(p, plate.size, flush=True)
