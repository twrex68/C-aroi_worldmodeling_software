"""Stage-A locator plate (S9) — the review plate for the ADQ-20…ADQ-26 batch.

AUTHOR_DECISION_QUEUE's standing rule is that decisions are delivered with
review plates. ADQ-22 (Farhold track) and ADQ-24 (the two unledgered
islands) are spatial questions, so this puts them on the world frame:

  * the R42-2 authored arcs, coloured per arc, with the Isles of Fain trend
    line drawn (straightness 0.989) and Deep Channel left unlined (0.748 —
    it is not a line);
  * the Farhold group: Titha, the fitted great-circle track through the
    14-member principal limb, the limb members, the near-satellites that
    rejected off-track, and the LP-ISL-097 group-column flag;
  * ALL SIX world-only bodies, with the two absent from the island ledger
    ringed in the alert colour — the ADQ-24 question;
  * the realized ceiling cell (ADQ/D1) for reference.

House render discipline (R38-2 / master prompt §7): hypsometric tint x
hillshade over the stitched elevation, flat neutral ocean, thin coastline,
graticule with degree labels, legend, canon-comparison numbers in the title.
This is a LOCATOR plate, not a terrain-texture review: texture is judged at
1:1 on the sheet plates (R28), not here.

Inputs (frozen): world_stitch_20260921_v1/world_stitch_v1.npz,
stage_a_measurements_20260921_v3.json, farhold_track_20260921_v3.json.
"""
import json
import sys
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
OUT = PUB / "stage_a_locator_plate_v1.png"

UP = 2                                   # upscale for label legibility
SEA = (208, 222, 234)
ARC_COL = {"ARC-01": (206, 78, 40), "ARC-02": (222, 150, 30),
           "ARC-03": (30, 132, 92)}
TRACK_COL = (140, 70, 190)
ALERT = (214, 32, 96)
SAT_COL = (110, 110, 118)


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


def main():
    if OUT.exists():
        raise SystemExit(f"REFUSED (S7-06 guard): {OUT.name} exists "
                         "(author-opened files lock republishing - publish "
                         "under a new name)")

    z = np.load(STITCH / "world_stitch_v1.npz", allow_pickle=False)
    elev, land, owner = z["elev"], z["land"], z["owner"]
    H, W = land.shape
    lat1, lon1 = M.world_latlon((H, W))
    meas = json.loads(MEAS.read_text(encoding="utf-8"))
    trk = json.loads(TRACK.read_text(encoding="utf-8"))

    def xy(lat, lon):
        """world lat/lon -> upscaled pixel centre"""
        x = (lon % 360.0) / 360.0 * W
        y = (M.WORLD_LAT_MAX - lat) / (2 * M.WORLD_LAT_MAX) * H
        return x * UP, y * UP

    # ---- base: hypso tint x hillshade on land, flat sea ----
    step_km = M.KM_PER_DEG * (2 * M.WORLD_LAT_MAX / H)
    zl = np.where(land, elev, 0.0)
    img = RND.hypso_tint(zl)
    hs = RND.hillshade01(zl, step_km, exag=1.6)[..., None]
    img = img * (0.5 + 0.5 * hs)
    img[~land] = SEA
    base = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
    base = base.resize((W * UP, H * UP), Image.LANCZOS)

    pad_t, pad_b, pad_l = 96, 300, 56
    canvas = Image.new("RGB", (W * UP + pad_l * 2, H * UP + pad_t + pad_b),
                       (250, 249, 246))
    canvas.paste(base, (pad_l, pad_t))
    d = ImageDraw.Draw(canvas)
    f9, f11, f13, f20 = font(9 * UP), font(11 * UP), font(13 * UP), font(20 * UP)

    def P(lat, lon):
        x, y = xy(lat, lon)
        return x + pad_l, y + pad_t

    # ---- coastline + graticule ----
    coast = land & ~ndimage.binary_erosion(land, np.ones((3, 3), bool))
    cy, cx = np.nonzero(coast)
    for yy, xx in zip(cy, cx):
        d.point((xx * UP + pad_l, yy * UP + pad_t), (92, 104, 112))
    for lon in range(0, 360, 30):
        x = lon / 360.0 * W * UP + pad_l
        d.line([(x, pad_t), (x, pad_t + H * UP)], (255, 255, 255), 1)
        d.text((x + 3, pad_t + 4), f"{lon}°E", (70, 78, 86), font=f9)
    for lat in (-75, -60, -45, -30, -15, 0, 15, 30, 45, 60, 75):
        y = (M.WORLD_LAT_MAX - lat) / (2 * M.WORLD_LAT_MAX) * H * UP + pad_t
        d.line([(pad_l, y), (pad_l + W * UP, y)],
               (255, 255, 255) if lat else (255, 235, 180), 1)
        d.text((pad_l + 4, y + 2), f"{lat}°", (70, 78, 86), font=f9)

    def ring(lat, lon, r, col, w=3, label=None, lab_col=None, dy=-1):
        x, y = P(lat, lon)
        d.ellipse([x - r, y - r, x + r, y + r], outline=col, width=w)
        if label:
            tw = d.textlength(label, font=f11)
            ly = y - r - 15 * UP if dy < 0 else y + r + 3 * UP
            d.rectangle([x - tw / 2 - 4, ly - 2, x + tw / 2 + 4,
                         ly + 13 * UP], fill=(255, 255, 255, 230))
            d.text((x - tw / 2, ly), label, lab_col or col, font=f11)

    def gc_path(v0, v1, n=140):
        """points along the minor great-circle arc v0->v1"""
        om = np.arccos(np.clip(np.dot(v0, v1), -1, 1))
        if om < 1e-9:
            return []
        return [latlon((np.sin((1 - t) * om) * v0 + np.sin(t * om) * v1)
                       / np.sin(om)) for t in np.linspace(0, 1, n)]

    def draw_gc(a, b, col, width=2, dash=False):
        pts = gc_path(unit(*a), unit(*b))
        prev = None
        for i, (la, lo) in enumerate(pts):
            p = P(la, lo)
            if prev is not None and abs(p[0] - prev[0]) < W * UP * 0.5:
                if not dash or (i // 4) % 2 == 0:
                    d.line([prev, p], col, width)
            prev = p

    # ---- the Farhold track ----
    t = trk["titha"]
    limb = trk["principal_limb"]["order_outward"]
    ids = {m["id"]: m for m in trk["members"] if m.get("lat") is not None}
    far_end = ids[limb[-1]["id"]]
    draw_gc((t["lat"], t["lon"]), (far_end["lat"], far_end["lon"]),
            TRACK_COL, 3)
    for m in limb:
        r = ids[m["id"]]
        ring(r["lat"], r["lon"], 5 * UP, TRACK_COL, 2)
    for m in trk["counter_limb"]:
        r = ids[m["id"]]
        ring(r["lat"], r["lon"], 5 * UP, TRACK_COL, 2, m["id"], dy=1)
    for m in trk["off_track_rejected"]:
        col = ALERT if m["km_from_titha"] > 10000 else SAT_COL
        ring(m["lat"], m["lon"], 5 * UP, col, 2,
             m["id"] if m["km_from_titha"] > 10000 else None)
        if m["km_from_titha"] > 10000:
            draw_gc((t["lat"], t["lon"]), (m["lat"], m["lon"]),
                    ALERT, 1, dash=True)
    ring(t["lat"], t["lon"], 9 * UP, TRACK_COL, 4, "TITHA 6,500 m")

    # ---- the authored arcs ----
    for aid, rec in meas["authored_arcs"].items():
        col = ARC_COL[aid]
        seq = rec["order_along_chain"]
        for s in seq:
            ring(s["lat"], s["lon"], 6 * UP, col, 3)
        if rec.get("straightness") and rec["straightness"] > 0.95:
            draw_gc((seq[0]["lat"], seq[0]["lon"]),
                    (seq[-1]["lat"], seq[-1]["lon"]), col, 3)
        mid = seq[len(seq) // 2]
        name = {"ARC-01": "ARC-01 Deep Channel",
                "ARC-02": "ARC-02 Anasura",
                "ARC-03": "ARC-03 Isles of Fain"}[aid]
        x, y = P(mid["lat"], mid["lon"])
        tw = d.textlength(name, font=f11)
        d.rectangle([x + 10 * UP - 4, y - 7 * UP, x + 10 * UP + tw + 4,
                     y + 6 * UP], fill=(255, 255, 255))
        d.text((x + 10 * UP, y - 6 * UP), name, col, font=f11)

    # ---- world-only bodies: the ADQ-24 question ----
    for c in meas["world_only_reconciliation"]["components"]:
        if c["max_elev_m"] >= 6000:
            continue
        if c["in_island_ledger_world_only"]:
            ring(c["lat"], c["lon"], 7 * UP, (60, 70, 80), 2,
                 c["ledger_id"], dy=1)
        else:
            ring(c["lat"], c["lon"], 11 * UP, ALERT, 4,
                 f"NOT IN LEDGER — {c['cells']} cells, "
                 f"{c['gap_to_nearest_sheet_land_km']:.0f} km offshore")

    # ---- ceiling ----
    rc = meas["realized_ceiling"]["at"]
    ring(rc["lat"], rc["lon"], 7 * UP, (120, 60, 30), 2,
         f"ceiling {meas['realized_ceiling']['max_elev_m']:.0f} m", dy=1)

    # ---- title + legend ----
    ab = meas["area_budget"]
    tl = trk["principal_limb"]
    d.text((pad_l, 16), "Cëaroi — STAGE-A LOCATOR PLATE (S9, 2026-09-21): "
           "the ADQ-20…ADQ-26 batch on the stitched world",
           (30, 34, 40), font=f20)
    d.text((pad_l, 16 + 26 * UP),
           f"world_stitch_20260921_v1 · 481×1024 · land "
           f"{ab['global_land_M_sqmi']} M sq mi ({ab['global_land_fraction']*100:.2f}%) "
           f"vs canon 152.66 (28.50%) = {ab['gap_vs_canon']['land_excess_pct']:+}% "
           f"· ocean {ab['gap_vs_canon']['ocean_shortfall_pct']:+}% "
           f"· hypsometric tint × hillshade (R38-2), no vertical exaggeration stated for relief",
           (70, 78, 86), font=f11)

    ly = pad_t + H * UP + 16
    rows = [
        (TRACK_COL, "Farhold hotspot (ADQ-22)",
         f"Titha + 14-member principal limb, bearing "
         f"{tl['mean_bearing_from_titha_deg']}° "
         f"(spread {tl['bearing_spread_deg'][0]}–{tl['bearing_spread_deg'][1]}°), "
         f"{tl['along_track_span_km'][0]:.0f}–{tl['along_track_span_km'][1]:.0f} km, "
         f"max cross-track {tl['max_cross_track_km']:.0f} km. "
         f"Size vs distance corr {tl['size_vs_along_track_corr']} — the LINE is "
         f"evidenced, the AGE progression is not."),
        (SAT_COL, "near-satellites, off-track",
         "W-ISL-03 / W-ISL-04 / LP-ISL-039 — rejected at the 750 km cross-track "
         "tolerance; W-03/W-04 only just (768 / 798 km)."),
        (ALERT, "ALERTS (ADQ-22 / ADQ-24)",
         "LP-ISL-097: in the Farhold group but 18,739 km away inside the Isles of "
         "Fain cluster — a round-1 CSV group-column slip (your CSV wins: reported, "
         "never moved).   Two ringed bodies: in the stitch, ABSENT from the island "
         "ledger — so R41 naming and the R42-2 hotspot answer never saw them. The "
         "192-cell one is the world's 2nd-largest standalone island."),
        (ARC_COL["ARC-03"], "ARC-03 Isles of Fain (ADQ-21)",
         "straightness 0.989 over 3,473 km, ~91–127 km offshore — a textbook arc; "
         "trend line drawn. A paired trench sits outboard, parallel."),
        (ARC_COL["ARC-01"], "ARC-01 Deep Channel (ADQ-21)",
         "straightness 0.748, nearest coasts on bearings 033°/085°/150°/358° — coast "
         "on every side. NOT a margin line; no trend line drawn. Trench pairing needs "
         "your call on which margin."),
        (ARC_COL["ARC-02"], "ARC-02 Anasura (ADQ-21)",
         "a single island, 157 km offshore — no trend exists to measure."),
    ]
    for col, head, body in rows:
        d.ellipse([pad_l, ly + 3, pad_l + 11 * UP, ly + 3 + 11 * UP],
                  outline=col, width=3)
        d.text((pad_l + 16 * UP, ly), head, col, font=f13)
        hw = d.textlength(head, font=f13)
        d.text((pad_l + 16 * UP + hw + 8 * UP, ly + 1), body,
               (60, 66, 74), font=f11)
        ly += 20 * UP

    d.text((pad_l, ly + 4 * UP),
           "Locator plate — feature POSITIONS and the questions attached to them. "
           "Terrain texture is judged at 1:1 on the sheet plates (R28), not here. "
           "Evidence: rf1/stage_a_measurements_20260921_v3.json, "
           "rf1/farhold_track_20260921_v3.json. Dossier: "
           "CEAROI_STAGE_A_RECONCILIATION_2026-09-21.md",
           (110, 116, 124), font=f11)

    PUB.mkdir(parents=True, exist_ok=True)
    canvas.save(OUT)
    print(f"published {OUT.name}  ({canvas.size[0]}x{canvas.size[1]})")


if __name__ == "__main__":
    main()
