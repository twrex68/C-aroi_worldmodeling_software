#!/usr/bin/env python3
"""
c1_range_type_proposal_v1.py -- the integrator's PROPOSED mountain type and front side for every numbered range
(R88-2), as data + plates, for the author's ruling. Nothing here is canon until ruled (master prompt §2).

    python c1_range_type_proposal_v1.py --atlas <range atlas dir> --out <new dir>

PROPOSAL rows: atlas id -> (proposed type, front bearing deg or None, confidence, alternatives, reasoning with its
evidence). Front semantics by type: collision = the side facing the DOWNGOING plate (the thrust front); cordillera /
volcanic arc = the trench (ocean) side; rift shoulder = the side facing the rift; alpine / dissected = none (symmetric
unless stated). Outputs proposal.json and <slug>_range_type_proposal_plate.png (ranges coloured by proposed type,
front arrows, numbered like the islands).
"""
import argparse
import json
from datetime import date
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import cearoi_render_v1 as RD

PROJECT = Path(__file__).resolve().parents[3]
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
TYPE_COL = {"himalayan (collision)": (150, 20, 120), "alpine": (200, 60, 50), "alpine (old, glaciated)": (90, 110, 190),
            "cordillera (Andean arc)": (230, 140, 20), "volcanic arc": (240, 60, 170), "rift shoulder": (60, 60, 60),
            "dissected upland (ancient orogen)": (110, 150, 60), "fjord coast": (40, 170, 170)}
H_, A_, O_, C_, V_, R_, D_, F_ = TYPE_COL.keys()

# id: (type, front bearing (deg from north) or None, confidence, alternatives, reasoning)
PROPOSAL = {
    # ---------------- LP (Lishan & Palantine) ----------------
    "LP-R05": (H_, 90, "ruled", "-", "LP-E008, author-resolved (R35: 'the Lishan continent subducting west under Palantine'; "
               "registry CB-01; R87-3 front on the Lishan side). N-S range; front EAST. FLAG: canon_final/02's plate table puts "
               "Lishan WEST and Palantine EAST; a west-dipping Lishan slab needs Lishan EAST of the suture -- one of the two must yield."),
    "LP-R04": (H_, 125, "high", "alpine", "LP-E052: your round-5 note names it one of 'the THREE ranges of the long interior "
               "system' with E008 and E002; it continues the E008 line NE (axis 36 deg). Same suture, same polarity: front on "
               "the SE (Lishan) side. Envelope 6,960 m, among the tallest: the collision rule (sutures are tallest) fits."),
    "LP-R02": (A_, None, "high", "himalayan", "LP-E002, the third range of the interior system, and the ring round the "
               "Riftlands (canon B2: a relict ocean basin closed by subduction beneath the ring). A collision ring, not a "
               "Himalaya: FRONT faces INWARD, toward the Riftlands (S/SW on the north arc, W on the east arc) -- drawn as "
               "'inward' on the plate."),
    "LP-R03": (A_, 282, "medium", "himalayan; dissected upland", "West of the Carrand basin, parallel to the E008-E052 spine "
               "(axis 12 deg). Canon: the Carrand Sea 'sits in the uplifted basin the collision trapped between the plates'. "
               "Reading: the RETRO-WEDGE of a doubly-vergent orogen (Tian Shan / Kunlun with the Tarim between) -- a thrust "
               "belt verging away from the suture, front WEST. Tall envelope (6,943 m) keeps it high."),
    "LP-R01": (A_, 296, "medium", "himalayan; dissected upland", "The northern continuation of R03 around the western lake "
               "(same retro-wedge reading), front WEST/NW. Alternative: an older belt the collision reactivated."),
    "LP-R06": (A_, 90, "medium", "himalayan", "On the southern neck, on the E008 line (axis 155 deg), envelope 6,728 m. "
               "The suture's southern tail as it dies out toward the connecting peninsula: alpine, keeping the E008 polarity "
               "(front EAST)."),
    "LP-R11": (A_, None, "low", "cordillera", "Small range near the southern tip (Minith approaches), 339 km long. No boundary "
               "names it; symmetric alpine massif."),
    "LP-R07": (A_, None, "low", "volcanic arc", "Small range on a SW island (not in the volcanic register). Symmetric "
               "island massif; the volcanic reading is open if you intend it as part of an arc."),
    "LP-R08": (V_, None, "ruled", "-", "Grand Fain (LP-ISL-003): 'Volcanic, one central volcano two medium' -- Isles of Fain "
               "arc (ARC-03, R42-2). Needs a VOLCANIC recipe (cones + radial drainage), not a range recipe. Trench side of the "
               "Fain arc is open (registry: 'relation to CB-01 plausible - open')."),
    "LP-R12": (V_, None, "ruled", "-", "Murtal (LP-ISL-017): 'Volcanic one medium' -- Isles of Fain arc (ARC-03)."),
    "LP-R09": (V_, None, "ruled", "-", "Sana Ger (LP-ISL-004): 'Volcanic, one central volcano in mountain range' -- ARC-02. "
               "A volcanic range: the central cone on a ridge."),
    # ---------------- Ela Tarem ----------------
    "ET-R03": (C_, 90, "high", "alpine", "N-S spine hard against the EAST coast (sea 133 km at 113 deg; 39% of the range within "
               "150 km of the sea). An ocean-facing margin: Andean cordillera, trench offshore EAST, front east."),
    "ET-R04": (C_, 90, "high", "himalayan", "Southern half of the same spine (axis 166 deg), same margin. The great lake on its "
               "WEST flank reads as a back-arc / intermontane basin. Currently himalayan -- no collision partner exists here."),
    "ET-R01": (C_, 90, "medium", "alpine", "NE coastal range (sea 234 km east), the northern end of the same margin."),
    # ---------------- Alturasia ----------------
    "AL-R01": (C_, 0, "medium", "himalayan", "E-W range along the NORTH coast (seaward flank 357 deg). An ocean-facing margin: "
               "cordillera, front NORTH."),
    "AL-R05": (C_, 90, "medium", "himalayan", "The 4,600-km N-S range down the eastern margin, continuous in plan with AL-R01 "
               "(an L-shaped margin belt wrapping the NE). Cordillera with front on the outer (EAST) coast -- confirm which coast "
               "is the open ocean; the measure found the inner embayment nearer at the centroid."),
    "AL-R07": (D_, None, "medium", "himalayan; alpine", "Very broad SW mass (3,700 x 1,450 km, 900 km from the sea, envelope "
               "5,051 m, moderate). Width with moderate height is the eroded-old-orogen signature (canon's 'ancient highlands': "
               "lower, wider, rounder, deeply dissected; craton-rich). Dissected upland."),
    "AL-R02": (A_, None, "low", "rocky coast", "Small island massif in the NW embayment."),
    "AL-R03": (A_, None, "low", "rocky coast", "Small island massif in the NW embayment."),
    "AL-R04": (A_, None, "low", "rocky coast", "Small island massif in the NW embayment."),
    "AL-R06": (A_, None, "low", "rocky coast", "Small island massif in the NW embayment."),
    # ---------------- Arisca & Ulthwain ----------------
    "AU-R01": (H_, 335, "high", "-", "ARISCA_ULTHWAIN-E018: your round-3 note 'collision front geometry: the Y-shaped system is "
               "the FRONT', with E003 as its high-plain hinterland (SSE). Also canon B6, the Meridian Suture / Ridgeline dividing "
               "Ulthwain (W) from Arisca (E). Collision; front NNW (away from E003). Keep himalayan."),
    "AU-R03": (A_, None, "medium", "dissected upland", "Interior SW range in Ulthwain (1,100 km from the sea, axis 150 deg). No "
               "boundary names it; canon places an ancient highland in the southern continent. Alpine (an older fold belt); the "
               "dissected-upland alternative if you intend it old and rounded."),
    "AU-R02": (C_, 90, "medium", "alpine", "Arisca's east-coast range (sea 234 km east, seaward flank 126 deg). Ocean-facing: "
               "cordillera, front EAST."),
    "AU-R04": (F_, 215, "high", "-", "Ersend (ARISCA_ULTHWAIN-ISL-001: 'sharply rising southern mountains'), 86% within 150 km of "
               "the sea, fjord district (D15). Keep fjord coast; the steep front on the south."),
    # ---------------- Karas Guran ----------------
    "KG-R01": (H_, None, "low", "alpine; cordillera", "The northern range (2,860 x 850 km, envelope 6,314 m, the tallest on the "
               "sheet). If Karas Guran carries one collision belt it is this one; the side of the front is not in any record -- "
               "ASK. No canon boundary exists for Karas Guran (back hemisphere)."),
    "KG-R02": (A_, None, "medium", "basin-and-range", "Western range beside the shield-lake chain (district 'shield_lakes' centred "
               "29.7S 233.2E). Alpine; the basin-and-range alternative if the lake chain is extensional."),
    "KG-R06": (A_, None, "medium", "rift shoulder", "Between the shield-lake chain and the south. Alpine."),
    "KG-R04": (R_, 90, "medium", "alpine", "West of the Karas Guran Riftlands (districts KG-E007/E008, your round 3: 'Make E20 of "
               "Karas Guran Riftlands instead'; rift blocks 25-39S, 245-273E). A rift SHOULDER, escarpment facing EAST into the rift."),
    "KG-R08": (R_, 90, "medium", "alpine", "N-S range at the rift's SW side (43S 254E). Rift shoulder, escarpment facing the rift (EAST)."),
    "KG-R03": (A_, None, "medium", "cordillera", "NE range near the north-east coast. Alpine."),
    "KG-R05": (A_, None, "low", "-", "Small east-coast island massif."),
    "KG-R07": (A_, None, "low", "-", "Small east-coast island massif."),
    # ---------------- Kethara ----------------
    "KE-R04": (C_, 262, "medium", "himalayan", "The 3,600-km N-S range down the WEST side (seaward flank 262 deg), envelope 8,424 m "
               "-- the world's highest. Ocean-facing margin: Andean cordillera, trench WEST, front west. FLAG 1: canon B3 put "
               "Kethara's cordillera on the EAST coast (old map; R47). FLAG 2: canon's rule 'collision sutures are the TALLEST' "
               "-- an arc holding the world's highest envelope needs your word (keep the envelope, or read KE-R04 as collision)."),
    "KE-R01": (C_, 279, "medium", "fjord coast", "Offshore NW island range, parallel to KE-R04's margin: an accreted arc terrane "
               "(forearc / island cordillera), front west."),
    "KE-R03": (C_, 270, "medium", "alpine", "Offshore W island range, same terrane belt, front west."),
    "KE-R02": (A_, None, "low", "cordillera", "Small NW island massif between R01 and R03."),
    # ---------------- Kal Ushar ----------------
    "KU-R04": (A_, None, "medium", "himalayan; dissected upland", "The central E-W belt (1,320 km), far inland (690 km). No boundary "
               "names it; an intracontinental belt (Tian Shan type). Canon described a N-S belt with two passes (old map) -- the "
               "drawn belt is E-W, with the gap to KU-R03 as its pass."),
    "KU-R03": (A_, None, "medium", "himalayan", "Eastern segment of the same belt."),
    # ---------------- Kal Torith, Maris, Sironia (northern shields) ----------------
    "KT-R01": (O_, None, "medium", "alpine", "Northern-shield belt, envelope 4,325 m, inland. Old orogen rejuvenated and glaciated "
               "(Caledonide / Scandes type, the Norway anchor): alpine recipe + the Stage E glacial pass."),
    "KT-R02": (O_, None, "medium", "himalayan", "Same reading (envelope 4,573 m). Currently himalayan -- too low and too far north for one."),
    "KT-R03": (O_, None, "medium", "himalayan", "Same reading (envelope 4,731 m)."),
    "MA-R01": (O_, None, "medium", "himalayan", "Maris northern arc belt (envelope 4,578 m). Old glaciated belt."),
    "MA-R02": (O_, None, "medium", "himalayan", "Maris south-western belt (envelope 4,228 m). Old glaciated belt."),
    "SI-R01": (O_, None, "medium", "himalayan", "Sironia's N-S spine (envelope 4,868 m). Old glaciated belt (Scandes analogue)."),
    "SI-R02": (O_, None, "medium", "alpine", "Sironia's SE-island range (envelope 4,128 m)."),
    # ---------------- Polnaria ----------------
    "PO-R01": (A_, None, "low", "rift shoulder (Transantarctic type)", "Ice-buried N-S range on the east side. Alpine under the ice; "
               "the Transantarctic reading (a rift-flank uplift) is the alternative."),
    "PO-R03": (A_, None, "low", "-", "Small ice-buried range."),
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--atlas", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    out = Path(a.out)
    if out.exists():
        raise SystemExit(f"REFUSED: {out} exists")
    atlas = json.loads((Path(a.atlas) / "range_atlas.json").read_text(encoding="utf-8"))
    rows, missing = [], []
    for slug, v in atlas["sheets"].items():
        for r in v["ranges"]:
            p = PROPOSAL.get(r["atlas_id"])
            if p is None:
                missing.append(r["atlas_id"]); continue
            now = max(r["family_mix_now"], key=r["family_mix_now"].get)
            rows.append(dict(atlas_id=r["atlas_id"], sheet=slug, now=now, proposed=p[0], front_bearing_deg=p[1], confidence=p[2],
                             alternatives=p[3], reasoning=p[4], area_km2=r["area_km2"], envelope_m=r["envelope_m"],
                             length_km=r["length_km"], width_km=r["width_km"], lat=r["lat"], lon=r["lon"]))
    assert not missing, missing
    out.mkdir(parents=True)
    cnt_now, cnt_new, area_now, area_new = {}, {}, {}, {}
    for r in rows:
        cnt_now[r["now"]] = cnt_now.get(r["now"], 0) + 1; cnt_new[r["proposed"]] = cnt_new.get(r["proposed"], 0) + 1
        area_now[r["now"]] = area_now.get(r["now"], 0) + r["area_km2"]; area_new[r["proposed"]] = area_new.get(r["proposed"], 0) + r["area_km2"]
    tot = sum(r["area_km2"] for r in rows)
    summ = dict(n=len(rows), now={k: dict(n=v, area_share=round(area_now[k] / tot, 3)) for k, v in cnt_now.items()},
                proposed={k: dict(n=v, area_share=round(area_new[k] / tot, 3)) for k, v in cnt_new.items()})
    (out / "proposal.json").write_text(json.dumps(dict(producer=Path(__file__).name, date=str(date.today()),
                                                       authority="R88-2 (proposal for the author's ruling)", atlas=Path(a.atlas).name,
                                                       summary=summ, ranges=rows), indent=1), encoding="utf-8")
    try:
        font = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 22); fs = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 15)
    except OSError:
        font = fs = None
    by = {r["atlas_id"]: r for r in rows}
    for slug, v in atlas["sheets"].items():
        pd = RF / (f"partition_20260924_v17d_{slug}" if (RF / f"partition_20260924_v17d_{slug}").exists() else f"partition_20260924_v17b_{slug}")
        P = np.load(pd / f"{slug}_partition.npz"); cls, lid = P["cls"], P["lake_id"]
        z = np.load(pd / f"{slug}_elev_feathered.npy")
        owner = np.load(RF / f"ranges_20260918_v3/{slug}_ranges.npz")["owner"]
        H, W = cls.shape
        f = max(1, int(np.ceil(max(H, W) / 1400)))
        s = (slice(0, H, f), slice(0, W, f))
        img = RD.render(z[s], 2.0 * f, cls[s], lid[s]).astype(np.float64) * 0.55 + 0.45 * 235
        lone = (cls == 5)[s]; img[lone] = img[lone] * 0.7 + 90 * 0.3
        for r in v["ranges"]:
            m = ((owner == r["range_id"]) & (cls == 4))[s]
            img[m] = img[m] * 0.35 + np.array(TYPE_COL[by[r["atlas_id"]]["proposed"]], np.float64) * 0.65
        im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
        for r in v["ranges"]:
            p = by[r["atlas_id"]]
            y_, x_ = r["centroid_yx"][0] / f, r["centroid_yx"][1] / f
            if p["front_bearing_deg"] is not None:
                b = np.radians(p["front_bearing_deg"]); L = 70
                x2, y2 = x_ + L * np.sin(b), y_ - L * np.cos(b)
                d.line([(x_, y_), (x2, y2)], fill=(0, 0, 0), width=5)
                ah = [(x2, y2), (x2 - 16 * np.sin(b - 0.5), y2 + 16 * np.cos(b - 0.5)), (x2 - 16 * np.sin(b + 0.5), y2 + 16 * np.cos(b + 0.5))]
                d.polygon(ah, fill=(0, 0, 0))
            lab = r["atlas_id"].split("-")[1]
            for ox in (-2, 2):
                for oy in (-2, 2):
                    d.text((x_ + ox + 8, y_ + oy - 30), lab, fill=(255, 255, 255), font=font)
            d.text((x_ + 8, y_ - 30), lab, fill=(10, 10, 10), font=font)
        head = Image.new("RGB", (im.size[0], 92), (250, 250, 250)); dh = ImageDraw.Draw(head)
        dh.text((6, 4), f"PROPOSED mountain types, {slug} (R88-2; for your ruling): colour = proposed type; arrow = the side the FRONT "
                        f"faces (collision: the downgoing plate; arc: the trench; rift shoulder: the rift). No arrow = symmetric.",
                fill=(10, 10, 10), font=fs)
        xk, yk = 6, 30
        for k, c in TYPE_COL.items():
            wdt = int(dh.textlength(k, font=fs)) if hasattr(dh, "textlength") else 8 * len(k)
            if xk + wdt + 24 > im.size[0]:
                xk, yk = 6, yk + 26
            dh.rectangle([xk, yk, xk + 18, yk + 16], fill=c); dh.text((xk + 22, yk), k, fill=(10, 10, 10), font=fs)
            xk += wdt + 40
        canvas = Image.new("RGB", (im.size[0], im.size[1] + 92), (250, 250, 250)); canvas.paste(head, (0, 0)); canvas.paste(im, (0, 92))
        canvas.save(out / f"{slug}_range_type_proposal_plate.png")
    print(json.dumps(summ, indent=1))


if __name__ == "__main__":
    main()
