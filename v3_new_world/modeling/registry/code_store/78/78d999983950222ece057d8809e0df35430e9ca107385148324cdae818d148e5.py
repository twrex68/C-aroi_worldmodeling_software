"""Districts v8 — the R35-4 D04 resolution (LP sheet ONLY; the other ten
sheets remain districts v7, whose plates the author confirmed sound).

The author: LP's D04? candidate (LP-E008, the southern segment of the long
interior system) "is a interior mountain range created by the lishan
continent subducting west under palantine" — NOT a trellis fold belt.
Class becomes D02 collision front (continental subduction, Himalaya
analog); the mechanism rides on the record verbatim and joins the L2
registry as the Lishan-Palantine convergent boundary (west-dipping,
Lishan descending).

Surgical on v7: the class raster changes ONLY on the E008 footprint
(code 2 -> 10); instance raster, geometry, latitude/area fields, glacial
overlay and every other record are byte-carried. The record gets the new
class, a recomputed stable ID (geometry hash includes the class) with the
old one kept as previous_stable_id, and the R35-4 note. Diff plate
published.
"""
import hashlib
import json
import sys
from datetime import date
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

PROJECT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(PROJECT / "v3_new_world/modeling/scripts"))

RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
V7 = RF / "districts_20260920_v7"
OUT = RF / "districts_20260920_v8"
PUB = PROJECT / "Review/overlays and ai output"
SLUG = "lp"
NID = 8                       # LP-E008
MECH = ("interior mountain range created by the Lishan continent "
        "subducting WEST under Palantine (author, R35-4 verbatim); "
        "west-dipping continental subduction, Lishan descending - "
        "L2 datum for the stage-A registry")


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def stable_id(slug, dcode, ys, xs):
    payload = f"{slug}|{dcode}|" + ",".join(
        f"{int(y)}:{int(x)}" for y, x in
        sorted(zip(ys.tolist(), xs.tolist())))
    return hashlib.sha1(payload.encode()).hexdigest()[:12]


def main():
    OUT.mkdir(exist_ok=True)
    if (OUT / f"{SLUG}_districts.json").exists():
        raise SystemExit("REFUSED (S7-06 guard): output exists")
    z = dict(np.load(V7 / f"{SLUG}_districts.npz", allow_pickle=False))
    rep = json.loads((V7 / f"{SLUG}_districts.json").read_text(
        encoding="utf-8"))
    d, inst = z["district"].copy(), z["instance"]
    m = inst == NID
    assert m.any() and (d[m] == 2).all(), "E008 must be the D04 footprint"
    d[m] = 10
    z["district"] = d
    rec = next(r for r in rep["instances"]
               if r["district_instance_id"] == f"LP-E{NID:03d}")
    ys, xs = np.nonzero(m)
    rec["previous_stable_id"] = rec["stable_feature_id"]
    rec["stable_feature_id"] = stable_id(SLUG, "D02", ys, xs)
    rec["class_id"] = "D02"
    rec["status"] = "author_resolved_v8"
    rec["note"] = ((rec["note"] + "; ") if rec["note"] else "") + MECH
    rep["class_counts"]["D02"] = rep["class_counts"].get("D02", 0) + len(ys)
    rep["class_counts"]["D04"] = rep["class_counts"].get("D04", 0) - len(ys)
    if rep["class_counts"].get("D04") == 0:
        del rep["class_counts"]["D04"]
    rep["producer"] = Path(__file__).name
    rep["date"] = str(date.today())
    rep["authority"] += " || v8: R35-4 (LP-E008 D04? -> D02, subduction " \
        "mechanism authored); class raster differs from v7 ONLY on the " \
        "E008 footprint"
    rep["provenance"]["districts_v7_npz"] = dict(
        path=f"v3_new_world/modeling/intermediates/rf1/districts_20260920_"
             f"v7/{SLUG}_districts.npz",
        sha256=sha256_file(V7 / f"{SLUG}_districts.npz"))
    inv = rep["invariants"]
    # I4 (byte-identical to v6) is SUPERSEDED by R35-4's authorized class
    # change; its v8 replacement asserts the diff is confined to E008.
    del inv["I4_class_raster_identical_to_v6"]
    rep["superseded_invariants"] = {
        "I4_class_raster_identical_to_v6":
            "superseded by R35-4 (LP-E008 D04? -> D02); replaced by "
            "I4v8_diff_confined_to_E008"}
    inv["I4v8_diff_confined_to_E008"] = bool(
        (np.load(V7 / f"{SLUG}_districts.npz", allow_pickle=False)
         ["district"] != d).sum() == int(m.sum()))
    assert inv["I4v8_diff_confined_to_E008"]
    np.savez_compressed(OUT / f"{SLUG}_districts.npz", **z)
    (OUT / f"{SLUG}_districts.json").write_text(json.dumps(rep, indent=1),
                                                encoding="utf-8")
    # carry the coverage products by reference note (files identical in v7)
    (OUT / "_NOTE.txt").write_text(
        "districts v8 = LP only (R35-4). Other ten sheets AND the LP "
        "coverage npz/components remain in districts_20260920_v7 "
        "(unchanged; loader falls through).", encoding="utf-8")

    up = 12
    Hb, Wb = d.shape
    img = np.full((Hb * up, Wb * up, 3), (205, 218, 228), np.uint8)
    img[np.kron(d > 0, np.ones((up, up), bool))] = (230, 226, 212)
    img[np.kron(np.isin(d, (1, 10)), np.ones((up, up), bool))] = \
        (110, 60, 50)
    mm = np.kron(m, np.ones((up, up), bool))
    img[mm] = (200, 60, 40)
    img[mm & ~ndimage.binary_erosion(mm, iterations=2)] = (255, 230, 0)
    im = Image.fromarray(img)
    dr = ImageDraw.Draw(im)
    f = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 16)
    dr.rectangle([8, 8, 700, 66], fill=(248, 246, 240))
    dr.text((14, 12), "LP districts v8 (R35-4): E008 D04? -> D02 collision "
            "front (yellow outline)", font=f, fill=(0, 0, 0))
    dr.text((14, 32), "Mechanism: Lishan subducting WEST under Palantine "
            "(west-dipping, Lishan descending).", font=f, fill=(0, 0, 0))
    dr.text((14, 50), "Class raster differs from v7 ONLY on this footprint.",
            font=f, fill=(0, 0, 0))
    im.save(OUT / f"{SLUG}_districts_v8_diff_plate.png")
    im.save(PUB / f"{SLUG}_districts_v8_diff_plate.png")
    print(f"DISTRICTS_V8_OK: LP-E008 -> D02 ({int(m.sum())} blocks), "
          "diff confined, plate published")


if __name__ == "__main__":
    main()
