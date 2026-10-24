"""Retain exact native bank/valley priority fields in the installed support line.

REUSE CHECK: searched code_inventory.csv, installed source support v1-v5,
the verified full-native Carry's 60-field schema, native land priority v2,
and pilot/installed driver interfaces. v5 carries water and class but does not
expose the saved bank/valley design target and ownership masks. Extend v5
through its patcher; do not infer or recreate those approved edits. See
ChatGPT/world_model/CODE_INTEGRATION_RECORD_2026-10-19.md.
"""
from hashlib import sha256
from pathlib import Path


SCRIPTS = Path(__file__).resolve().parents[1]
SOURCE = SCRIPTS / "l3_source_support_v5.py"
TARGET = SCRIPTS / "l3_source_support_v6.py"
EXPECTED = "af18965fe128845df550794727247724f256151230b1cdefeb0db1ce016b7771"

APPEND = r'''

def attach_verified_land_priority(tile, native, names):
    """Copy approved pre-fit bank/valley targets and masks exactly.

    The field-name map is data supplied. This does not decide the later
    continent fit; it prevents its approved source controls from being lost.
    """
    roles = ('design_fixed', 'fixed_bank', 'design_target', 'bank_active',
             'valley_active', 'inner_bank', 'land_target', 'land_shift',
             'legacy_outlets')
    if not isinstance(names, dict) or set(names) != set(roles):
        raise ValueError('Exact native land-priority role mapping required')
    if len(set(names.values())) != len(names) or any(k not in native for k in names.values()):
        raise ValueError('Native land-priority source missing or duplicated')
    shape = tile['source_reference_m'].shape
    if any(native[k].shape != shape or native[k].dtype == object for k in names.values()):
        raise ValueError('Native land-priority field registration')
    get = lambda role: native[names[role]]
    fixed, bank = get('design_fixed'), get('fixed_bank')
    active, valley, inner = get('bank_active'), get('valley_active'), get('inner_bank')
    if any(a.dtype != np.bool_ for a in (fixed, bank, active, valley, inner,
                                        get('legacy_outlets'))):
        raise ValueError('Native land-priority mask dtype')
    if (np.any(bank & ~fixed) or np.any(inner & ~bank)
            or np.any(bank & ~tile['protect'])
            or np.any(tile['outlets'][bank])
            or np.any(inner & ~active)):
        raise ValueError('Native bank ownership or driver protection')
    if (not np.array_equal(get('design_target'), tile['z_start'])
            or not np.isfinite(get('land_target')[active | valley]).all()
            or not np.isfinite(get('land_shift')[active | valley]).all()):
        raise ValueError('Native land-priority target/shift')
    out = tile.copy()
    out.update(
        source_design_fixed=fixed.copy(),
        source_fixed_bank=bank.copy(),
        source_design_target_m=get('design_target').copy(),
        source_bank_active=active.copy(),
        source_valley_active=valley.copy(),
        source_inner_bank=inner.copy(),
        source_land_target_m=get('land_target').copy(),
        source_land_shift_m=get('land_shift').copy(),
        source_legacy_outlets=get('legacy_outlets').copy(),
    )
    return out
'''


def main():
    raw = SOURCE.read_bytes()
    if sha256(raw).hexdigest() != EXPECTED:
        raise SystemExit("REFUSED: support v5 differs from pinned parent")
    body = raw.decode("utf-8").replace("\r\n", "\n") + APPEND
    if TARGET.exists() and TARGET.read_text(encoding="utf-8") != body:
        raise SystemExit("REFUSED: support v6 exists with different content")
    TARGET.write_text(body, encoding="utf-8", newline="\n")
    print("support v6 sha256", sha256(TARGET.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
