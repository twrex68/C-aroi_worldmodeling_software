"""Repair the pinned v48 empty-domain bank check at working precision.

REUSE CHECK: searched the code inventory, installed Stage D versions and the
v48 failure record. Driver v48 already has the required empty-ledger gate;
source support v13 defines the verified float64 Carry target and float32
working start. Extend that guard in the same producer line. No new solver,
terrain equation, source field or runner is needed.
"""

import hashlib
import os
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
SOURCE = HERE / "l3_mountain_lem_v48.py"
TARGET = HERE / "l3_mountain_lem_v49.py"
EXPECTED = "9f39355181706d9d559e19153a2bcc907d030be828d11d2a9765bc8050dc81cc"


def replace_once(body, old, new):
    if body.count(old) != 1:
        raise SystemExit("REFUSED: unexpected v48 patch point: " + old[:80])
    return body.replace(old, new, 1)


def main():
    raw = SOURCE.read_bytes()
    if hashlib.sha256(raw).hexdigest() != EXPECTED:
        raise SystemExit("REFUSED: driver v48 differs from pinned parent")
    body = raw.decode("utf-8").replace("\r\n", "\n")
    body = replace_once(body,
'''        bank_count_v48 = None
        if "source_bank_active" in F.files:
            bank_mask_v48 = F["source_bank_active"][sw]
            if "source_design_target_m" not in F.files or not np.array_equal(
                    z[bank_mask_v48], F["source_design_target_m"][sw][bank_mask_v48]):
                raise SystemExit("REFUSED v48: no-growth bank target differs from verified source")
            bank_count_v48 = int(bank_mask_v48.sum())''',
'''        bank_count_v48 = None
        bank_cast_max_v49 = None
        if "source_bank_active" in F.files:
            bank_mask_v48 = F["source_bank_active"][sw]
            if "source_design_target_m" not in F.files:
                raise SystemExit("REFUSED v49: source bank has no design target")
            bank_target64_v49 = F["source_design_target_m"][sw][bank_mask_v48]
            bank_start64_v49 = F["z_start"][sw][bank_mask_v48]
            bank_target32_v49 = bank_target64_v49.astype(np.float32)
            if (not np.isfinite(bank_target64_v49).all()
                    or not np.isfinite(bank_target32_v49).all()
                    or not np.array_equal(bank_start64_v49, bank_target64_v49)
                    or not np.array_equal(z[bank_mask_v48], bank_target32_v49)):
                raise SystemExit("REFUSED v49: no-growth bank differs from verified source at working precision")
            bank_count_v48 = int(bank_mask_v48.sum())
            bank_cast_max_v49 = (float(np.max(np.abs(bank_target64_v49 - bank_target32_v49.astype(np.float64))))
                                 if bank_target64_v49.size else 0.0)''')
    body = replace_once(body,
'''                             source_height_bit_exact=True, bank_target_bit_exact=(bank_count_v48 is not None),
                             bank_cells=bank_count_v48, window_yxhw=[y0w, x0w, H, W])''',
'''                             source_height_bit_exact=True,
                             bank_target_working_bit_exact=(bank_count_v48 is not None),
                             bank_target_cast_max_abs_m=bank_cast_max_v49,
                             bank_cells=bank_count_v48, window_yxhw=[y0w, x0w, H, W])''')
    body = replace_once(body, "report['no_growth_v48'] = no_growth_v48", "report['no_growth_v49'] = no_growth_v48")
    if TARGET.exists():
        if TARGET.read_text(encoding="utf-8") != body:
            raise SystemExit("REFUSED: driver v49 exists with different content")
    else:
        temporary = TARGET.with_name(TARGET.name + ".tmp")
        with temporary.open("x", encoding="utf-8", newline="\n") as stream:
            stream.write(body)
            stream.flush()
            os.fsync(stream.fileno())
        if temporary.read_text(encoding="utf-8") != body:
            raise SystemExit("REFUSED: driver v49 temporary readback")
        os.replace(temporary, TARGET)
    if TARGET.read_text(encoding="utf-8") != body:
        raise SystemExit("REFUSED: driver v49 final readback")
    print("driver v49 sha256", hashlib.sha256(TARGET.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
