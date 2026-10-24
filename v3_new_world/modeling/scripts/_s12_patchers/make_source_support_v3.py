"""Port the verified native Carry water identity contract into source support v3.

REUSE CHECK: searched code_inventory.csv, installed source support v1/v2, the
full-native Carry exporter/checker and carrand_lake_identity_v1. The latter is
the exact source of the migration rule; the installed v2 support already owns
datum and approved-bed reads but has no pool/reach identity attachment. This
same-line patch extends v2; it does not create another reader or runner. See
ChatGPT/world_model/CODE_INTEGRATION_RECORD_2026-10-19.md.
"""
from hashlib import sha256
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]
SOURCE = SCRIPTS / "l3_source_support_v2.py"
TARGET = SCRIPTS / "l3_source_support_v3.py"
EXPECTED = "2c0491d634ba29c4f080acf1e6c473fdfec88496d696c6d642633b46dfbeb0f9"

APPEND = r'''

def migrate_water_identities(legacy, kind, feature, regional_code, ledger,
                             regional_pool_feature_code):
    """Carry pool IDs separately from flowing-water feature codes.

    Port of the verified native Carry migration rule. ``kind`` uses 1 for
    water and 2 for a protected water island. Reservations are input data;
    they are never inferred from feature names or the old partition ID.
    """
    if not all(a.shape == legacy.shape for a in (kind, feature, regional_code)):
        raise ValueError("Water identity registration")
    lake = legacy.astype(np.int32, copy=True)
    body = np.zeros(legacy.shape, np.int32)
    wet = kind == 1
    replaced = {r["legacy_lake_id"] for row in ledger["named_lakes"]
                for r in row["source_legacy_ids"]}
    if np.any(np.isin(legacy, list(replaced)) & ~wet & (kind != 2)):
        raise ValueError("Original replaced lake has unsupported current cells")
    lake[wet | (kind == 2)] = 0
    body[wet] = feature[wet]
    for row in ledger["named_lakes"]:
        use = wet & (feature == row["feature_code"])
        lake[use] = row["reserved_production_lake_id"]
    regional = wet & (feature == regional_pool_feature_code) & (regional_code > 0)
    body[regional] = regional_code[regional]
    for row in ledger["intermediate_basin_reservations"]:
        use = regional & (regional_code == row["basin_code"])
        lake[use] = row["reserved_production_lake_id"]
    return dict(lake_id=lake, water_body_code=body, active=wet | (kind == 2))


def attach_physical_water(fields, physical, regional_code, ledger,
                          regional_pool_feature_code):
    """Attach source water, bed, depth and IDs without changing terrain math.

    ``physical`` comes from an explicitly bound native source reader. The
    caller must separately apply island elevation and driver protection rules.
    Uncalled, the v2 path is byte-identical. This is pre-fit source, not a
    hydraulic or final-terrain acceptance operation.
    """
    legacy = fields["lake_id"]
    shape = legacy.shape
    names = ("kind", "feature_id", "solid_m", "water_m", "depth_m")
    if any(physical[name].shape != shape for name in names) or regional_code.shape != shape:
        raise ValueError("Physical water window registration")
    wet = physical["kind"] == 1
    island = physical["kind"] == 2
    if (not np.isfinite(physical["water_m"][wet]).all()
            or not np.isfinite(physical["solid_m"][wet | island]).all()
            or not np.isfinite(physical["depth_m"][wet]).all()
            or np.any(physical["depth_m"][wet] < 0)):
        raise ValueError("Invalid source water surface, bed or depth")
    ids = migrate_water_identities(legacy, physical["kind"],
                                   physical["feature_id"], regional_code, ledger,
                                   regional_pool_feature_code)
    out = fields.copy()
    out.update(legacy_lake_id=legacy.copy(), lake_id=ids["lake_id"],
               water_body_code=ids["water_body_code"],
               source_water_surface_m=physical["water_m"].copy(),
               source_water_bed_m=physical["solid_m"].copy(),
               source_water_depth_m=physical["depth_m"].copy(),
               source_water_feature_id=physical["feature_id"].copy(),
               source_water_active=wet.copy(), source_water_island=island.copy())
    return out
'''


def main():
    raw = SOURCE.read_bytes()
    if sha256(raw).hexdigest() != EXPECTED:
        raise SystemExit("REFUSED: support v2 differs from pinned parent")
    body = raw.decode("utf-8").replace("\r\n", "\n") + APPEND
    if TARGET.exists() and TARGET.read_text(encoding="utf-8") != body:
        raise SystemExit("REFUSED: support v3 exists with different content")
    TARGET.write_text(body, encoding="utf-8", newline="\n")
    print("support v3 sha256", sha256(TARGET.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
