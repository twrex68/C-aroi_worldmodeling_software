"""Stage-A locator plate v4 (S9) — the review plate for ADQ-20…ADQ-26.

v3 supersedes v1/v2 (published, preserved). v1 had three layout defects
visible on its own render: labels on the Farhold bodies ran off the left
edge of the canvas; the Farhold cluster (Titha, W-ISL-02/03/04 and both
unledgered bodies inside ~10°) overplotted into an unreadable knot; and the
legend text overran the right edge. v2 added a clamped-and-led label
placer, a wrapped legend and a FARHOLD INSET at 6x -- but its own render
showed the title third line crossing the map, inset labels spilling out of
the inset panel and colliding with the legend, and the footer clipped at the
canvas edge. v3 replaced the inset's long labels with NUMBERED CALLOUTS and
a key beneath the panel, but under-reserved the key's height, so its last
four entries fell off the canvas and the footer collided with it. v4 sizes
the key to its actual content and moves the footer below it. v4 is the
published plate; v1-v3 are preserved as the layout record.

Content (unchanged from v1): the R42-2 authored arcs with the Isles of Fain
trend line drawn and Deep Channel deliberately unlined (0.748 — not a
line); the Farhold group with its fitted great-circle track, limb members,
off-track near-satellites and the LP-ISL-097 group-column flag; all six
world-only bodies with the two absent from the island ledger ringed in the
alert colour; the realized ceiling cell.

House render discipline (R38-2 / master prompt §7): hypsometric tint x
hillshade, flat neutral ocean, thin coastline, graticule with degree
labels, legend, canon-comparison numbers in the title. LOCATOR plate:
texture is judged at 1:1 on the sheet plates (R28), not here.
"""
import json
import sys
import textwrap
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

PROJECT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import cearoi_metric_v1 as M
import cearoi_render_v1 as RND

RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
STITCH = RF / "world_stitch_20260921_v1"
MEAS = RF / "stage_a_measurements_20260921_v3.json"
TRACK = RF / "farhold_track_20260921_v3.json"
PUB = PROJECT / "Review/overlays and ai output"
OUT = PUB / "stage_a_locator_plate_v4.png"

UP = 2
INSET_ZOOM = 6
INSET_BOX = (-16.0, 20.0, 0.0, 36.0)      # lat0, lat1, lon0, lon1
SEA = (208, 222, 234)
ARC_COL = {"ARC-01": (206, 78, 40), "ARC-02": (222, 150, 30),
           "ARC-03": (30, 132, 92)}
TRACK_COL = (140, 70, 190)
ALERT = (214, 32, 96)
SAT_COL = (105, 105, 115)
INK = (38, 42, 48)


def font(sz):
    for n in ("segoeui.ttf", "arial.ttf", "DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(n, sz)
        except OSError:
            continue
    return ImageFont.load_default()


def unit(lat, lon):
    p, l = np.radians(lat), np.radians(lon)
    return np.array([np.cos(p) * np.cos(l), np.cos(p) * np.sin(l), np.sin(p)])


def latlon(v):
    v = v / np.linalg.norm(v)
    return (np.degrees(np.arcsin(v[2])),
            np.degrees(np.arctan2(v[1], v[0])) % 360.0)


def gc_path(v0, v1, n=160):
    om = np.arccos(np.clip(np.dot(v0, v1), -1, 1))
    if om < 1e-9:
        return []
    return [latlon((np.sin((1 - t) * om) * v0 + np.sin(t * om) * v1)
                   / np.sin(om)) for t in np.linspace(0, 1, n)]


def main():
    if OUT.exists():
        raise SystemExit(f"REFUSED (S7-06 guard): {OUT.name} exists "
                         "(author-opened files lock republishing — publish "
                         "under a new name)")

    z = np.load(STITCH / "world_stitch_v1.npz", allow_pickle=False)
    elev, land = z["elev"], z["land"]
    H, W = land.shape
    meas = json.loads(MEAS.read_text(encoding="utf-8"))
    trk = json.loads(TRACK.read_text(encoding="utf-8"))

    # ---- shared base render ----
    step_km = M.KM_PER_DEG * (2 * M.WORLD_LAT_MAX / H)
    zl = np.where(land, elev, 0.0)
    rgb = RND.hypso_tint(zl) * (0.5 + 0.5 *
                                RND.hillshade01(zl, step_km, exag=1.6)[..., None])
    rgb[~land] = SEA
    coast = land & ~ndimage.binary_erosion(land, np.ones((3, 3), bool))
    rgb[coast] = (92, 104, 112)
    base_arr = np.clip(rgb, 0, 255).astype(np.uint8)
    base = Image.fromarray(base_arr)

    main_img = base.resize((W * UP, H * UP), Image.LANCZOS)
    mw, mh = main_img.size

    # ---- inset crop ----
    la0, la1, lo0, lo1 = INSET_BOX
    r0 = int((M.WORLD_LAT_MAX - la1) / (2 * M.WORLD_LAT_MAX) * H)
    r1 = int((M.WORLD_LAT_MAX - la0) / (2 * M.WORLD_LAT_MAX) * H)
    c0, c1 = int(lo0 / 360.0 * W), int(lo1 / 360.0 * W)
    crop = base.crop((c0, r0, c1, r1))
    iw, ih = (c1 - c0) * INSET_ZOOM, (r1 - r0) * INSET_ZOOM
    inset = crop.resize((iw, ih), Image.LANCZOS)

    pad_l, pad_t, gap = 56, 140, 26
    key_h = 540
    legend_w = 1180
    cw = pad_l * 2 + max(mw, iw + gap + legend_w)
    ch = pad_t + mh + gap + max(ih + key_h, 560) + 40
    canvas = Image.new("RGB", (cw, ch), (250, 249, 246))
    canvas.paste(main_img, (pad_l, pad_t))
    inset_x, inset_y = pad_l, pad_t + mh + gap
    canvas.paste(inset, (inset_x, inset_y))
    d = ImageDraw.Draw(canvas)
    f9, f11, f12, f14, f21 = (font(9 * UP), font(11 * UP), font(12 * UP),
                              font(14 * UP), font(21 * UP))

    def Pm(lat, lon):
        return ((lon % 360.0) / 360.0 * W * UP + pad_l,
                (M.WORLD_LAT_MAX - lat) / (2 * M.WORLD_LAT_MAX) * H * UP + pad_t)

    def Pi(lat, lon):
        return (((lon % 360.0) / 360.0 * W - c0) * INSET_ZOOM + inset_x,
                ((M.WORLD_LAT_MAX - lat) / (2 * M.WORLD_LAT_MAX) * H - r0)
                * INSET_ZOOM + inset_y)

    def in_inset(lat, lon):
        return la0 <= lat <= la1 and lo0 <= (lon % 360.0) <= lo1

    # ---- graticules ----
    for lon in range(0, 360, 30):
        x = lon / 360.0 * W * UP + pad_l
        d.line([(x, pad_t), (x, pad_t + mh)], (255, 255, 255), 1)
        d.text((x + 3, pad_t + 4), f"{lon}°E", (70, 78, 86), font=f9)
    for lat in (-75, -60, -45, -30, -15, 0, 15, 30, 45, 60, 75):
        y = (M.WORLD_LAT_MAX - lat) / (2 * M.WORLD_LAT_MAX) * H * UP + pad_t
        d.line([(pad_l, y), (pad_l + mw, y)],
               (255, 235, 180) if lat == 0 else (255, 255, 255), 1)
        d.text((pad_l + 4, y + 2), f"{lat}°", (70, 78, 86), font=f9)
    d.rectangle([inset_x, inset_y, inset_x + iw, inset_y + ih],
                outline=(120, 128, 136), width=2)
    for lon in range(int(lo0), int(lo1) + 1, 5):
        x, _ = Pi(0, lon)
        d.line([(x, inset_y), (x, inset_y + ih)], (255, 255, 255), 1)
        d.text((x + 3, inset_y + 4), f"{lon}°E", (70, 78, 86), font=f9)
    for lat in range(int(la0), int(la1) + 1, 5):
        _, y = Pi(lat, lo0)
        d.line([(inset_x, y), (inset_x + iw, y)], (255, 255, 255), 1)
        d.text((inset_x + 4, y + 2), f"{lat}°", (70, 78, 86), font=f9)
    # the inset's footprint on the main map
    tl_, br_ = Pm(la1, lo0), Pm(la0, lo1)
    d.rectangle([tl_[0], tl_[1], br_[0], br_[1]], outline=(120, 128, 136),
                width=2)
    d.text((br_[0] + 5, tl_[1]), "inset", (120, 128, 136), font=f9)

    # ---- label placer: clamped, with a leader when it has to move ----
    placed = []

    def label(px, py, text, col, r, prefer=(0, -1)):
        tw = d.textlength(text, font=f11)
        th = 13 * UP
        bx = px - tw / 2 + prefer[0] * (r + tw / 2 + 6)
        by = py + prefer[1] * (r + th + 4) if prefer[1] else py - th / 2
        bx = min(max(bx, pad_l + 2), cw - tw - 6)
        by = min(max(by, 2), ch - th - 4)
        tries = 0
        while any(not (bx + tw < ox or ox + ow < bx or
                       by + th < oy or oy + oh < by)
                  for ox, oy, ow, oh in placed) and tries < 40:
            by += th + 3
            if by > ch - th - 4:
                by = max(2, py - 120)
                bx = min(bx + tw * 0.35, cw - tw - 6)
            tries += 1
        placed.append((bx, by, tw, th))
        d.rectangle([bx - 4, by - 2, bx + tw + 4, by + th],
                    fill=(255, 255, 255))
        d.text((bx, by), text, col, font=f11)
        ax, ay = bx + tw / 2, by + th / 2
        if (ax - px) ** 2 + (ay - py) ** 2 > (r + 26) ** 2:
            d.line([(px, py), (ax, ay)], col, 1)

    def ring(P, lat, lon, r, col, w=3, text=None, prefer=(0, -1)):
        x, y = P(lat, lon)
        d.ellipse([x - r, y - r, x + r, y + r], outline=col, width=w)
        if text:
            label(x, y, text, col, r, prefer)

    def draw_gc(P, a, b, col, width=2, dash=False):
        prev = None
        for i, (la, lo) in enumerate(gc_path(unit(*a), unit(*b))):
            p = P(la, lo)
            if prev is not None and abs(p[0] - prev[0]) < mw * 0.5:
                if not dash or (i // 4) % 2 == 0:
                    d.line([prev, p], col, width)
            prev = p

    t = trk["titha"]
    limb = trk["principal_limb"]["order_outward"]
    ids = {m["id"]: m for m in trk["members"] if m.get("lat") is not None}
    far_end = ids[limb[-1]["id"]]

    # ============ MAIN MAP ============
    draw_gc(Pm, (t["lat"], t["lon"]), (far_end["lat"], far_end["lon"]),
            TRACK_COL, 3)
    for m in limb:
        r = ids[m["id"]]
        ring(Pm, r["lat"], r["lon"], 5 * UP, TRACK_COL, 2)
    ring(Pm, ids[limb[-1]["id"]]["lat"], ids[limb[-1]["id"]]["lon"], 5 * UP,
         TRACK_COL, 2, f"track end {limb[-1]['along_track_km']:.0f} km", (1, 0))
    for m in trk["off_track_rejected"]:
        if m["km_from_titha"] > 10000:
            ring(Pm, m["lat"], m["lon"], 6 * UP, ALERT, 3,
                 f"{m['id']} — in Farhold, 18,739 km away", (1, 0))
            draw_gc(Pm, (t["lat"], t["lon"]), (m["lat"], m["lon"]),
                    ALERT, 1, dash=True)
    ring(Pm, t["lat"], t["lon"], 9 * UP, TRACK_COL, 4, "TITHA", (-1, 0))

    for aid, rec in meas["authored_arcs"].items():
        col, seq = ARC_COL[aid], rec["order_along_chain"]
        for s in seq:
            ring(Pm, s["lat"], s["lon"], 6 * UP, col, 3)
        if rec.get("straightness") and rec["straightness"] > 0.95:
            draw_gc(Pm, (seq[0]["lat"], seq[0]["lon"]),
                    (seq[-1]["lat"], seq[-1]["lon"]), col, 3)
        nm = {"ARC-01": "ARC-01 Deep Channel  (0.748 — not a line)",
              "ARC-02": "ARC-02 Anasura  (1 island)",
              "ARC-03": "ARC-03 Isles of Fain  (0.989)"}[aid]
        s = seq[len(seq) // 2]
        label(*Pm(s["lat"], s["lon"]), nm, col, 8 * UP, (1, 0))

    rc = meas["realized_ceiling"]["at"]
    ring(Pm, rc["lat"], rc["lon"], 7 * UP, (120, 60, 30), 2,
         f"ceiling {meas['realized_ceiling']['max_elev_m']:.0f} m", (1, 0))

    # ============ FARHOLD INSET (numbered callouts + key below) ======
    callouts = []

    def callout(lat, lon, r, col, w, text):
        x, y = Pi(lat, lon)
        d.ellipse([x - r, y - r, x + r, y + r], outline=col, width=w)
        n = len(callouts) + 1
        bx, by = x + r + 3, y - 7 * UP
        bx = min(bx, inset_x + iw - 16 * UP)
        d.ellipse([bx, by, bx + 14 * UP, by + 14 * UP], fill=col)
        tw = d.textlength(str(n), font=f11)
        d.text((bx + 7 * UP - tw / 2, by + 1 * UP), str(n),
               (255, 255, 255), font=f11)
        callouts.append((n, col, text))

    draw_gc(Pi, (t["lat"], t["lon"]), (far_end["lat"], far_end["lon"]),
            TRACK_COL, 4)
    for m in limb:
        r = ids[m["id"]]
        if in_inset(r["lat"], r["lon"]):
            ring(Pi, r["lat"], r["lon"], 7 * UP, TRACK_COL, 3)
    callout(t["lat"], t["lon"], 12 * UP, TRACK_COL, 5,
            "TITHA (W-ISL-01) — 6,500 m active canon peak, 380,000 sq mi; "
            "the young end of the track")
    for c in meas["world_only_reconciliation"]["components"]:
        if c["max_elev_m"] >= 6000 or not in_inset(c["lat"], c["lon"]):
            continue
        if not c["in_island_ledger_world_only"]:
            callout(c["lat"], c["lon"], 13 * UP, ALERT, 4,
                    f"NOT IN THE LEDGER — {c['cells']} cells, "
                    f"{c['gap_to_nearest_sheet_land_km']:.0f} km of open water "
                    f"from the nearest sheet land (ADQ-24)")
    for m in trk["counter_limb"]:
        r = ids[m["id"]]
        if in_inset(r["lat"], r["lon"]):
            callout(r["lat"], r["lon"], 8 * UP, TRACK_COL, 3,
                    f"{m['id']} — counter-limb, "
                    f"{abs(m['along_track_km']):.0f} km on the far side of Titha")
    for m in trk["off_track_rejected"]:
        if m["km_from_titha"] < 10000 and in_inset(m["lat"], m["lon"]):
            callout(m["lat"], m["lon"], 8 * UP, SAT_COL, 3,
                    f"{m['id']} — off-track by {m['cross_track_km']:.0f} km")
    for c in meas["world_only_reconciliation"]["components"]:
        if c["max_elev_m"] >= 6000 or not in_inset(c["lat"], c["lon"]):
            continue
        if c["in_island_ledger_world_only"]:
            x, y = Pi(c["lat"], c["lon"])
            d.ellipse([x - 8 * UP, y - 8 * UP, x + 8 * UP, y + 8 * UP],
                      outline=(60, 70, 80), width=2)

    ky = inset_y + ih + 8
    d.text((inset_x, ky), f"FARHOLD INSET ×{INSET_ZOOM} — "
           "the ADQ-22 / ADQ-24 ground", INK, font=f12)
    ky += 17 * UP
    for n, col, text in callouts:
        d.ellipse([inset_x, ky + 1, inset_x + 14 * UP, ky + 1 + 14 * UP],
                  fill=col)
        tw = d.textlength(str(n), font=f11)
        d.text((inset_x + 7 * UP - tw / 2, ky + 2 * UP), str(n),
               (255, 255, 255), font=f11)
        for i, line in enumerate(textwrap.wrap(text, 62)):
            d.text((inset_x + 20 * UP, ky + i * 14 * UP), line,
                   (60, 66, 74), font=f11)
            last = i
        ky += (last + 1) * 14 * UP + 5
    d.text((inset_x, ky + 2), "grey rings: the ledgered W-ISL bodies "
           "(W-ISL-02/03/04)", (110, 116, 124), font=f11)

    # ---- title ----
    ab = meas["area_budget"]
    tl = trk["principal_limb"]
    d.text((pad_l, 18), "Cëaroi — STAGE-A LOCATOR PLATE (S9, 2026-09-21): "
           "the ADQ-20…ADQ-26 batch on the stitched world", INK, font=f21)
    for i, line in enumerate(textwrap.wrap(
            f"world_stitch_20260921_v1 · 481×1024 · land "
            f"{ab['global_land_M_sqmi']} M sq mi "
            f"({ab['global_land_fraction']*100:.2f}%) vs canon 152.66 "
            f"(28.50%) = {ab['gap_vs_canon']['land_excess_pct']:+}% · ocean "
            f"{ab['gap_vs_canon']['ocean_shortfall_pct']:+}% (ADQ-23) · "
            f"hypsometric tint × hillshade (R38-2) · locator plate: texture "
            f"is judged at 1:1 on the sheet plates (R28), not here", 155)):
        d.text((pad_l, 20 + 26 * UP + i * 15 * UP), line, (70, 78, 86),
               font=f11)

    # ---- legend, wrapped ----
    lx, ly = inset_x + iw + gap, inset_y
    rows = [
        (TRACK_COL, "Farhold hotspot (ADQ-22)",
         f"Titha + a {tl['n']}-member principal limb on bearing "
         f"{tl['mean_bearing_from_titha_deg']}° (spread "
         f"{tl['bearing_spread_deg'][0]}–{tl['bearing_spread_deg'][1]}°), "
         f"running {tl['along_track_span_km'][0]:.0f}–"
         f"{tl['along_track_span_km'][1]:.0f} km with max cross-track "
         f"{tl['max_cross_track_km']:.0f} km. Titha is the largest member and "
         f"the only active canon peak. HONEST CAVEAT: size vs distance "
         f"correlates only {tl['size_vs_along_track_corr']} — the LINE is well "
         f"evidenced, the AGE progression is not."),
        (SAT_COL, "near-satellites, off-track",
         "W-ISL-03 (798 km) and W-ISL-04 (768 km) reject only just outside the "
         "750 km cross-track tolerance, so they read as Titha's own edifice "
         "rather than trail members; LP-ISL-039 rejects at 1,153 km."),
        (ALERT, "ALERTS (ADQ-22 / ADQ-24)",
         "LP-ISL-097 is in the Farhold group but sits 18,739 km away inside the "
         "Isles of Fain cluster — a round-1 CSV group-column slip. Your CSV "
         "wins (R41), so it is reported, never silently moved.   The two ringed "
         "bodies in the inset are in the stitched world but ABSENT from the "
         "island ledger, so R41 naming and the R42-2 hotspot answer never saw "
         "them. The 192-cell one is the world's second-largest standalone "
         "island, 1,482 km from Titha on bearing 357.4°."),
        (ARC_COL["ARC-03"], "ARC-03 Isles of Fain (ADQ-21)",
         "straightness 0.989 over 3,473 km at ~91–127 km offshore — a textbook "
         "arc; trend line drawn. A paired trench sits outboard, parallel."),
        (ARC_COL["ARC-01"], "ARC-01 Deep Channel (ADQ-21)",
         "straightness 0.748, with nearest coasts on bearings 033° / 085° / "
         "150° / 358° — coast on every side. NOT a margin line, so no trend "
         "line is drawn. Trench pairing needs your call on which margin."),
        (ARC_COL["ARC-02"], "ARC-02 Anasura (ADQ-21)",
         "a single island 157 km offshore — no trend exists to measure."),
    ]
    for col, head, body in rows:
        d.ellipse([lx, ly + 3, lx + 11 * UP, ly + 3 + 11 * UP],
                  outline=col, width=3)
        d.text((lx + 17 * UP, ly), head, col, font=f14)
        ly += 17 * UP
        for line in textwrap.wrap(body, 108):
            d.text((lx + 17 * UP, ly), line, (60, 66, 74), font=f11)
            ly += 14 * UP
        ly += 8
    d.text((pad_l, ch - 34 * UP),
           "Evidence: rf1/stage_a_measurements_20260921_v3.json · "
           "rf1/farhold_track_20260921_v3.json", (110, 116, 124), font=f11)
    d.text((pad_l, ch - 19 * UP),
           "Dossier: CEAROI_STAGE_A_RECONCILIATION_2026-09-21.md · "
           "questions batched as ADQ-20…ADQ-26 in AUTHOR_DECISION_QUEUE.md",
           (110, 116, 124), font=f11)

    PUB.mkdir(parents=True, exist_ok=True)
    canvas.save(OUT)
    print(f"published {OUT.name}  ({canvas.size[0]}x{canvas.size[1]})")


if __name__ == "__main__":
    main()
