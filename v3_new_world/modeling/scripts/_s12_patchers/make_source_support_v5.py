"""Bind exact, verified native source fields to the installed driver contract.

REUSE CHECK: searched code_inventory.csv, source_support v1-v4, the verified
full-native exporter/checker and its saved tiles, and Stage C v26 / driver v44.
v4 already verifies tile provenance, but compact reference_from_field loses
the later bank, valley and island edits. The pilot's named modules cannot be
imported across trees under OL-1.4. Append a generic exact-field adapter to
the installed support line; do not regenerate the approved source. See
ChatGPT/world_model/CODE_INTEGRATION_RECORD_2026-10-19.md.
"""
from hashlib import sha256
from pathlib import Path


SCRIPTS = Path(__file__).resolve().parents[1]
SOURCE = SCRIPTS / "l3_source_support_v4.py"
TARGET = SCRIPTS / "l3_source_support_v5.py"
EXPECTED = "8449bebfc2043919d5f5ecf4dc221e4918df3a4e7e843072ff4bd0fdf067c17e"

APPEND = r'''

def bind_verified_native_tile(native, names, core_fields):
    """Expose an exact saved source tile without changing its terrain math.

    ``native`` must come from VerifiedNativeSource.read. ``names`` maps the
    generic roles below to the saved field names; regional names stay in data.
    ``core_fields`` names existing Stage C arrays to copy from the same tile.
    This is a tile-level contract, not a growth run or final terrain result.
    """
    roles = (
        'reference', 'class', 'lake_id', 'legacy_reference', 'legacy_class',
        'legacy_lake_id', 'plain_datum', 'plain_active', 'feature_shift',
        'selected_water', 'support_active', 'minimum_land', 'water_body_code',
        'water_surface', 'water_bed', 'water_depth', 'water_feature_id',
        'water_island', 'driver_protect', 'driver_outlets',
    )
    if not isinstance(names, dict) or set(names) != set(roles):
        raise ValueError('Exact native role mapping required')
    if len(set(names.values())) != len(names):
        raise ValueError('Duplicate native role source')
    if not core_fields or len(set(core_fields)) != len(core_fields):
        raise ValueError('Explicit unique Stage C core fields required')
    if any(k not in native for k in (*names.values(), *core_fields)):
        raise ValueError('Verified native tile is missing a required field')
    shape = native[names['reference']].shape
    if len(shape) != 2 or any(native[k].shape != shape or native[k].dtype == object
                               for k in (*names.values(), *core_fields)):
        raise ValueError('Native source field registration')

    get = lambda role: native[names[role]]
    wet = get('selected_water')
    island = get('water_island')
    support = get('support_active')
    plain = get('plain_active')
    protect = get('driver_protect')
    outlets = get('driver_outlets')
    if any(a.dtype != np.bool_ for a in (wet, island, support, plain, protect, outlets)):
        raise ValueError('Native source mask dtype')
    # Fine water islands are separately owned solid cells, outside the datum
    # support mask in the verified source; wet and plain cells are inside it.
    if np.any(wet & island) or np.any((wet | plain) & ~support):
        raise ValueError('Native source mask ownership')
    if (not np.isfinite(get('reference')).all()
            or not np.isfinite(get('water_surface')[wet]).all()
            or not np.isfinite(get('water_bed')[wet | island]).all()
            or not np.isfinite(get('water_depth')[wet]).all()):
        raise ValueError('Nonfinite native source height or water')
    if np.any(np.abs(get('water_surface')[wet] - get('water_bed')[wet]
                     - get('water_depth')[wet]) > 1e-6):
        raise ValueError('Native water surface/bed/depth disagree')
    if (np.any(~protect[wet | island]) or np.any(outlets[island])
            or np.any(get('class')[island] != 12)
            or np.any(get('lake_id')[island] != 0)):
        raise ValueError('Native water or island driver ownership')
    if np.any(get('lake_id')[~wet & ~island] != get('legacy_lake_id')[~wet & ~island]):
        raise ValueError('Unrelated lake identity changed')

    out = {key: native[key].copy() for key in core_fields}
    out.update(
        source_reference_m=get('reference').copy(),
        source_cls=get('class').copy(),
        source_lake_id=get('lake_id').copy(),
        source_legacy_reference_m=get('legacy_reference').copy(),
        source_legacy_cls=get('legacy_class').copy(),
        source_legacy_lake_id=get('legacy_lake_id').copy(),
        source_plain_datum_m=get('plain_datum').copy(),
        source_plain_active=plain.copy(),
        source_feature_shift_m=get('feature_shift').copy(),
        source_selected_water=wet.copy(),
        source_support_active=support.copy(),
        source_minimum_land_height_m=get('minimum_land').copy(),
        source_water_body_code=get('water_body_code').copy(),
        source_water_surface_m=get('water_surface').copy(),
        source_water_bed_m=get('water_bed').copy(),
        source_water_depth_m=get('water_depth').copy(),
        source_water_feature_id=get('water_feature_id').copy(),
        source_water_island=island.copy(),
        protect=protect.copy(), outlets=outlets.copy(),
    )
    # z_start may be rounded to the source's float32 working precision while
    # the physical surface is retained in float64; retain both exact arrays.
    if 'z_start' in out and np.any(np.abs(out['z_start'][wet] - out['source_water_surface_m'][wet]) > 1e-4):
        raise ValueError('Wet start differs from source water surface')
    return out
'''


def main():
    raw = SOURCE.read_bytes()
    if sha256(raw).hexdigest() != EXPECTED:
        raise SystemExit("REFUSED: support v4 differs from pinned parent")
    body = raw.decode("utf-8").replace("\r\n", "\n") + APPEND
    if TARGET.exists() and TARGET.read_text(encoding="utf-8") != body:
        raise SystemExit("REFUSED: support v5 exists with different content")
    TARGET.write_text(body, encoding="utf-8", newline="\n")
    print("support v5 sha256", sha256(TARGET.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
