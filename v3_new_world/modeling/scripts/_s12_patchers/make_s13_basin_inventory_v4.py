"""Extend the same H3 inventory line with independent physical lake IDs.

REUSE CHECK: H3 v3 has basin and legacy-lake routing; source support v2
has the approved sparse physical identity and bed interface. This adds a
separate physical inventory, not a second checker. See work record.
"""
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "c1_s13_basin_inventory_v3.py"
TARGET = ROOT / "c1_s13_basin_inventory_v4.py"
EXPECTED = "6c44082f96fb916ef646655ac52f2fa0ded85ffa6a554051d2203e35ecd7a75b"


def one(body, old, new):
    if body.count(old) != 1:
        raise SystemExit(f"REFUSED: H3 v3 anchor count {body.count(old)}: {old[:60]!r}")
    return body.replace(old, new)


PHYSICAL = '''    physical_rows = []
    if a.physical_lake_npz is not None:
        with np.load(a.physical_lake_npz, allow_pickle=False) as payload:
            required = ("flat_index", "feature_id", "water_surface_m", "bed_elevation_m", "depth_m")
            if set(payload.files) != set(required):
                raise ValueError("Physical-lake payload fields differ from approved interface")
            physical = {key: payload[key] for key in required}
        flat = physical["flat_index"]
        if any(value.ndim != 1 or value.size != flat.size for value in physical.values()):
            raise ValueError("Physical-lake sparse fields have inconsistent length")
        if (np.any(flat < 0) or np.any(flat >= z.size)
                or not np.all((cls.ravel()[flat] == 2) | (lake_id.ravel()[flat] > 0))
                or not np.allclose(z.ravel()[flat], physical["water_surface_m"], rtol=0, atol=1e-3)):
            raise ValueError("Physical-lake cells or surface differ from final terrain")
        physical_rows = PHYS.physical_lake_inventory(physical, area, lake_id)
        summ["physical_lake_features"] = dict(source=a.physical_lake_npz,
            source_sha256=sha_file(a.physical_lake_npz), count=len(physical_rows),
            cells=int(flat.size), routed_outlets_qualified=False)
'''


def main():
    raw = SOURCE.read_bytes()
    if sha256(raw).hexdigest() != EXPECTED:
        raise SystemExit("REFUSED: H3 v3 differs from pinned parent")
    body = raw.decode("utf-8").replace("\r\n", "\n")
    body = one(body, "c1_s13_basin_inventory_v3.py (CANDIDATE, physical-bed reporting; v2 parent.",
        "c1_s13_basin_inventory_v4.py (CANDIDATE, physical IDs; v3 parent. REUSE CHECK: v3 H3 and source support v2; see work record.\n\n"
        "c1_s13_basin_inventory_v3.py (CANDIDATE, physical-bed reporting; v2 parent.")
    body = one(body, "import cearoi_erosion_v5 as E5", "import cearoi_erosion_v5 as E5\nimport l3_source_support_v2 as PHYS")
    body = one(body, 'VERSION = "c1_s13_basin_inventory_v3"', 'VERSION = "c1_s13_basin_inventory_v4"')
    anchor = '    ap.add_argument("--water-surface", default=None, help="paired physical water-surface npy; NaN outside supplied lake IDs")'
    body = one(body, anchor, anchor + '\n    ap.add_argument("--physical-lake-npz", default=None, help="independent sparse physical lake IDs and beds")')
    anchor = '    summ["masks"] = dict(interior_mask=a.interior_mask, district_mask=a.district_mask, continent_ids=a.continent_ids)'
    body = one(body, anchor, PHYSICAL + anchor)
    anchor = '    (out / "summary.json").write_text(json.dumps(summ, indent=1, default=str), encoding="utf-8")'
    body = one(body, anchor,
        '    if a.physical_lake_npz is not None:\n'
        '        with open(out / f"{a.slug}_physical_lake_inventory.csv", "w", newline="", encoding="utf-8") as f:\n'
        '            fn = list(physical_rows[0].keys()) if physical_rows else ["feature_id"]\n'
        '            w = csv.DictWriter(f, fieldnames=fn)\n'
        '            w.writeheader(); w.writerows(physical_rows)\n' + anchor)
    if TARGET.exists() and TARGET.read_text(encoding="utf-8") != body:
        raise SystemExit("REFUSED: H3 v4 already exists with different content")
    if not TARGET.exists():
        TARGET.write_text(body, encoding="utf-8", newline="\n")
    print("H3 v4 sha256", sha256(TARGET.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
