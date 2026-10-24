"""Consume verified native source class/identity fields in the installed driver.

REUSE CHECK: searched code_inventory.csv, installed D44 and source support
v1-v5, pilot D45-v48, and the 1,920 verified native Carry tiles. Pilot drivers
use named cross-tree imports and cannot be promoted under OL-1.3/1.4. D44 has
two legacy-partition class reads; extend that same driver with an opt-in exact
source class and a fail-closed physical-field contract. See
ChatGPT/world_model/CODE_INTEGRATION_RECORD_2026-10-19.md.
"""
from hashlib import sha256
from pathlib import Path


SCRIPTS = Path(__file__).resolve().parents[1]
SOURCE = SCRIPTS / "l3_mountain_lem_v44.py"
TARGET = SCRIPTS / "l3_mountain_lem_v45.py"
EXPECTED = "00f9600626ea55af37606e927762fea57866a669a5b3cdfce9f2390294fd12e7"


def replace_once(body, old, new):
    if body.count(old) != 1:
        raise SystemExit(f"REFUSED: expected one occurrence of {old[:70]!r}")
    return body.replace(old, new, 1)


def main():
    raw = SOURCE.read_bytes()
    if sha256(raw).hexdigest() != EXPECTED:
        raise SystemExit("REFUSED: driver v44 differs from pinned parent")
    body = raw.decode("utf-8").replace("\r\n", "\n")
    body = replace_once(body, "import l3_source_support_v1 as SOURCE",
                        "import l3_source_support_v5 as SOURCE")
    body = replace_once(body,
        '    cls = P["cls"][sw]\n    z_rec = np.load(RF / part / f"{slug}_elev_feathered.npy")[sw].astype(np.float32)',
        '''    source_native_on = "source_cls" in F.files
    source_native_report = None
    if source_native_on:
        required_native = (
            "source_reference_m", "source_lake_id", "source_water_body_code",
            "source_water_surface_m", "source_water_bed_m", "source_water_depth_m",
            "source_water_feature_id", "source_selected_water", "source_water_island",
            "source_minimum_land_height_m", "source_support_active",
        )
        missing_native = [key for key in required_native if key not in F.files]
        if missing_native:
            raise SystemExit(f"REFUSED v45: incomplete native source field: {missing_native}")
        cls = F["source_cls"][sw]
        wet_native = F["source_selected_water"][sw]
        island_native = F["source_water_island"][sw]
        lake_native = F["source_lake_id"][sw]
        surface_native = F["source_water_surface_m"][sw]
        bed_native = F["source_water_bed_m"][sw]
        depth_native = F["source_water_depth_m"][sw]
        if (cls.shape != zs.shape or wet_native.dtype != np.bool_
                or island_native.dtype != np.bool_ or np.any(wet_native & island_native)
                or np.any(~prot[wet_native | island_native])
                or np.any(outl[island_native])
                or np.any(cls[island_native] != 12)
                or np.any(lake_native[island_native] != 0)
                or not np.isfinite(surface_native[wet_native]).all()
                or not np.isfinite(bed_native[wet_native | island_native]).all()
                or not np.isfinite(depth_native[wet_native]).all()
                or np.any(np.abs(surface_native[wet_native] - bed_native[wet_native]
                                  - depth_native[wet_native]) > 1e-6)
                or np.any(np.abs(zs[wet_native].astype(np.float64)
                                  - surface_native[wet_native]) > 1e-4)):
            raise SystemExit("REFUSED v45: native source water/class/protection contract")
        source_native_report = dict(wet_cells=int(wet_native.sum()),
                                    protected_island_cells=int(island_native.sum()),
                                    distinct_lake_ids=int(np.unique(lake_native[wet_native]).size),
                                    exact_reference_in_field=True,
                                    physical_water_in_field=True,
                                    final_fit_complete=False)
    else:
        cls = P["cls"][sw]
    z_rec = np.load(RF / part / f"{slug}_elev_feathered.npy")[sw].astype(np.float32)''')
    body = replace_once(body,
        '            ln32 = P["cls"][ya32:yb32, xa32:xb32] == 5',
        '            ln32 = (F["source_cls"][ya32:yb32, xa32:xb32] if source_native_on else P["cls"][ya32:yb32, xa32:xb32]) == 5')
    body = replace_once(body,
        "    if source_floor_report:\n        report['source_shore_minimum'] = source_floor_report",
        "    if source_floor_report:\n        report['source_shore_minimum'] = source_floor_report\n    if source_native_report is not None:\n        report['verified_native_source_v45'] = source_native_report")
    if TARGET.exists() and TARGET.read_text(encoding="utf-8") != body:
        raise SystemExit("REFUSED: driver v45 exists with different content")
    TARGET.write_text(body, encoding="utf-8", newline="\n")
    print("driver v45 sha256", sha256(TARGET.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
