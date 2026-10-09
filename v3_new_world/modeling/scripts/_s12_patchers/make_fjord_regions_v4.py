#!/usr/bin/env python3
r"""make_fjord_regions_v4.py -- Builder C1 patcher: c1_fjord_regions_v3.py -> c1_fjord_regions_v4.py.

v4 (R122-1): a new default-OFF flag --districts <npz>. The npz carries one uint8 label array per sheet
(key = slug; 0 = background, n = the n-th district), the author's confirmed fjord districts
(rf1/fjord_districts_20261002_v1/fjord_districts.npz). With --districts set, the fjord-country GROUND is that
sheet's district mask (NOT the D15 class-8 blocks or a --zone), each present district label becomes its OWN
region (no MERGE_KM merge, no MIN_KM2 drop, no --close-km/--wobble gap-fill: the author's outlines are already
closed filled polygons), and the axis / t / w are computed per district exactly as v3 does per region. The npz
output (region, t, w) is byte-identical in format, so Stage C / driver / Stage E consume it UNCHANGED.

With --districts NOT set, v4 is BIT-EXACT to v3 (proven by replay against a tracked v3 generation).

Also: PROJECT honours the env var CEAROI_PROJECT when set (so the producer can run from a builder workspace);
unset == parents[3], i.e. v3's value when installed in scripts/.

Usage:
    python make_fjord_regions_v4.py            # write c1_fjord_regions_v4.py beside this patcher
    python make_fjord_regions_v4.py --check    # verify source hash + idempotent regeneration; no write needed
"""
import argparse
import hashlib
from pathlib import Path

SCRIPTS = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
SRC = SCRIPTS / "c1_fjord_regions_v3.py"
SRC_SHA = "ce23dfdfe6f2d6a34b7e1c1808f0e9b482254ad88225d46720c98ddda90f1078"
OUT = Path(__file__).resolve().parent / "c1_fjord_regions_v4.py"

REPLACEMENTS = [
    # 1 -- docstring header
    (
        '"""\nc1_fjord_regions_v3.py -- v2 with the extension as ITS OWN region',
        '"""\nc1_fjord_regions_v4.py -- v3 + --districts <npz> (R122-1): the author\'s confirmed fjord districts (one uint8\n'
        'label array per sheet, key = slug; rf1/fjord_districts_<date>_v1/fjord_districts.npz) ARE the fjord-country ground.\n'
        'Each present district label becomes its own region (no MERGE_KM, no MIN_KM2 drop, no --close-km/--wobble: the\n'
        'outlines are already closed filled polygons); axis / t / w are computed per district exactly as v3 per region. The\n'
        'npz (region, t, w) format is unchanged, so Stage C / driver / Stage E consume it unchanged. No --districts = v3\n'
        'bit-exact. PROJECT also honours $CEAROI_PROJECT when set (unset == parents[3]).\n\n'
        'c1_fjord_regions_v3.py -- v2 with the extension as ITS OWN region',
    ),
    # 2 -- PROJECT env override (gated; unset == v3)
    (
        "PROJECT = Path(__file__).resolve().parents[3]\n",
        "import os as _os\n"
        "PROJECT = Path(_os.environ[\"CEAROI_PROJECT\"]) if _os.environ.get(\"CEAROI_PROJECT\") else Path(__file__).resolve().parents[3]\n",
    ),
    # 3 -- argparse --districts
    (
        '    ap.add_argument("--axis", choices=("snap", "pca", "ew", "ns"), default="snap")\n',
        '    ap.add_argument("--axis", choices=("snap", "pca", "ew", "ns"), default="snap")\n'
        '    ap.add_argument("--districts", default=None, help="v4 (R122-1): tracked fjord-district npz (one uint8 label array per sheet, key=slug); each present district = its own region. None = v3 bit-exact")\n',
    ),
    # 4 -- ground source: districts branch before the zone branch
    (
        "    if a.zone:\n        fz = np.load(a.zone); q_ = int(fz[\"q\"])\n",
        "    if a.districts:\n"
        "        D_ = np.load(a.districts)\n"
        "        if slug not in D_.files:\n"
        "            raise SystemExit(f\"REFUSED: {slug} is not a key in the districts npz {a.districts} (keys: {list(D_.files)})\")\n"
        "        dist_lab = D_[slug].astype(np.int64)\n"
        "        if dist_lab.shape != (H, W):\n"
        "            raise SystemExit(f\"REFUSED: district array shape {dist_lab.shape} != sheet shape {(H, W)} for {slug}\")\n"
        "        ground = dist_lab > 0\n"
        "        src = f\"fjord districts R122-1 ({Path(a.districts).parent.name}/{Path(a.districts).name}); each label a region\"\n"
        "    elif a.zone:\n        fz = np.load(a.zone); q_ = int(fz[\"q\"])\n",
    ),
    # 5 -- skip close/wobble for authored districts
    (
        "    if a.close_km > 0:                                     # gap-fill the patchy 96-px district marks into one organic region\n",
        "    if a.close_km > 0 and a.districts is None:             # gap-fill the patchy 96-px district marks (v4: skipped for authored districts)\n",
    ),
    # 6 -- region forming: districts = direct labels, else v3 merge
    (
        "    # merge blocks within MERGE_KM into regions\n"
        "    near = ndimage.distance_transform_edt(~ground, sampling=(dy, dx)) <= a.merge_km / 2.0\n"
        "    lab, n = ndimage.label(near, np.ones((3, 3), bool))\n"
        "    lab = np.where(ground, lab, 0)\n"
        "    area = np.bincount(lab.ravel(), minlength=n + 1).astype(np.float64) * dy * dx\n"
        "    keep = [i for i in range(1, n + 1) if area[i] >= MIN_KM2]\n",
        "    if a.districts is not None:                            # v4 (R122-1): each authored district is its own region\n"
        "        present = sorted(int(v) for v in np.unique(dist_lab[ground]) if v > 0)\n"
        "        lab = np.zeros((H, W), np.int32)\n"
        "        for _rid2, _dv in enumerate(present, 1):\n"
        "            lab[(dist_lab == _dv) & ground] = _rid2\n"
        "        n = len(present); keep = list(range(1, n + 1))\n"
        "        area = np.bincount(lab.ravel(), minlength=n + 1).astype(np.float64) * dy * dx\n"
        "    else:\n"
        "        # merge blocks within MERGE_KM into regions\n"
        "        near = ndimage.distance_transform_edt(~ground, sampling=(dy, dx)) <= a.merge_km / 2.0\n"
        "        lab, n = ndimage.label(near, np.ones((3, 3), bool))\n"
        "        lab = np.where(ground, lab, 0)\n"
        "        area = np.bincount(lab.ravel(), minlength=n + 1).astype(np.float64) * dy * dx\n"
        "        keep = [i for i in range(1, n + 1) if area[i] >= MIN_KM2]\n",
    ),
    # 7 -- record districts in the report params (json only; npz unchanged)
    (
        "params=dict(merge_km=a.merge_km, close_km=a.close_km, wobble_km=a.wobble_km, min_km2=MIN_KM2, taper_km=a.taper_km, centre=a.centre, axis=a.axis),",
        "params=dict(merge_km=a.merge_km, close_km=a.close_km, wobble_km=a.wobble_km, min_km2=MIN_KM2, taper_km=a.taper_km, centre=a.centre, axis=a.axis, districts=a.districts),",
    ),
]


def build(text):
    for i, (old, new) in enumerate(REPLACEMENTS, 1):
        c = text.count(old)
        assert c == 1, f"replacement {i}: expected exactly 1 occurrence, found {c}"
        text = text.replace(old, new, 1)
    return text


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    raw = SRC.read_bytes()                                     # CRLF-preserving
    sha = hashlib.sha256(raw).hexdigest()
    assert sha == SRC_SHA, f"source sha mismatch: {sha} != {SRC_SHA}"
    text_lf = raw.decode("utf-8").replace("\r\n", "\n")        # work in LF space
    out_lf = build(text_lf)
    out_bytes = out_lf.replace("\n", "\r\n").encode("utf-8")   # back to CRLF
    v4sha = hashlib.sha256(out_bytes).hexdigest()
    if a.check:
        assert build(text_lf) == out_lf, "non-idempotent build"
        if OUT.exists():
            assert OUT.read_bytes() == out_bytes, "on-disk c1_fjord_regions_v4.py differs from a fresh build"
            print("CHECK OK: source sha matches, build idempotent, on-disk v4 matches.")
        else:
            print("CHECK OK: source sha matches, build idempotent (v4 not yet written).")
        print("v4 sha256:", v4sha)
        return
    OUT.write_bytes(out_bytes)
    print("wrote", OUT)
    print("v3 sha256:", sha)
    print("v4 sha256:", v4sha)


if __name__ == "__main__":
    main()
