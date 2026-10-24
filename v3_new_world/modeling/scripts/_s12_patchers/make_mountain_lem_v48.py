"""Add a verified empty-domain completion to the pinned Stage D driver.

REUSE CHECK: searched installed driver versions, the code inventory, the saved
v47 bank failure and completion records. Closest assets are driver v47's tile
ledger and science gates, source support v13's exact Carry field contract, and
s13_complete_v5's acceptance distinction. Extend v47 at its report boundary;
no replacement driver, source-data change or terrain-equation change.
"""

import hashlib
import os
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
SOURCE = HERE / "l3_mountain_lem_v47.py"
TARGET = HERE / "l3_mountain_lem_v48.py"
EXPECTED = "4418c9bbcfe668c5ab6132bbef1fc9efa9fd0b9fb6bdf89b20a5f924b50e01f8"


def replace_once(body, old, new):
    if body.count(old) != 1:
        raise SystemExit("REFUSED: unexpected v47 patch point: " + old[:80])
    return body.replace(old, new, 1)


def main():
    raw = SOURCE.read_bytes()
    if hashlib.sha256(raw).hexdigest() != EXPECTED:
        raise SystemExit("REFUSED: driver v47 differs from pinned parent")
    body = raw.decode("utf-8").replace("\r\n", "\n")
    body = replace_once(body, "import argparse\nimport json\n", "import argparse\nimport hashlib\nimport json\n")
    body = replace_once(body, "    report = dict(producer=Path(__file__).name, slug=slug, generation=out.name, date=str(date.today()), tag=a.tag,",
'''    # v48: an empty mountain domain is a valid held-land case only when all
    # saved terrain and source-bank targets survive exactly and every gate is green.
    no_growth_v48 = None
    if not ledger:
        if dom.any() or tiles or not np.array_equal(z, zs) or not np.array_equal(z_raw, zs) or not all(g.values()):
            raise SystemExit("REFUSED v48: empty tile ledger without exact held terrain and green gates")
        bank_count_v48 = None
        if "source_bank_active" in F.files:
            bank_mask_v48 = F["source_bank_active"][sw]
            if "source_design_target_m" not in F.files or not np.array_equal(
                    z[bank_mask_v48], F["source_design_target_m"][sw][bank_mask_v48]):
                raise SystemExit("REFUSED v48: no-growth bank target differs from verified source")
            bank_count_v48 = int(bank_mask_v48.sum())
        field_digest_v48 = hashlib.sha256()
        with (Path(a.field) / f"{slug}_uplift_field.npz").open("rb") as stream_v48:
            for chunk_v48 in iter(lambda: stream_v48.read(1 << 20), b""):
                field_digest_v48.update(chunk_v48)
        no_growth_v48 = dict(reason="no eligible mountain-growth cells", field_sha256=field_digest_v48.hexdigest(),
                             source_height_bit_exact=True, bank_target_bit_exact=(bank_count_v48 is not None),
                             bank_cells=bank_count_v48, window_yxhw=[y0w, x0w, H, W])
        steps_v48 = dict(p50=0.0, max=0, capped=0)
    else:
        steps_v48 = dict(p50=float(np.median([t_["steps"] for t_ in ledger])),
                         max=int(max(t_["steps"] for t_ in ledger)),
                         capped=int(sum(1 for t_ in ledger if t_["stopped_at"] is None)))
    report = dict(producer=Path(__file__).name, slug=slug, generation=out.name, date=str(date.today()), tag=a.tag,''')
    body = replace_once(body,
'''                  steps=dict(p50=float(np.median([t_["steps"] for t_ in ledger])), max=int(max(t_["steps"] for t_ in ledger)),
                             capped=int(sum(1 for t_ in ledger if t_["stopped_at"] is None))),''',
'''                  steps=steps_v48,''')
    body = replace_once(body,
'''    if source_floor_report:
        report['source_shore_minimum'] = source_floor_report''',
'''    if no_growth_v48 is not None:
        report['no_growth_v48'] = no_growth_v48
    if source_floor_report:
        report['source_shore_minimum'] = source_floor_report''')
    if TARGET.exists():
        if TARGET.read_text(encoding="utf-8") != body:
            raise SystemExit("REFUSED: driver v48 exists with different content")
    else:
        temporary = TARGET.with_name(TARGET.name + ".tmp")
        with temporary.open("x", encoding="utf-8", newline="\n") as stream:
            stream.write(body)
            stream.flush()
            os.fsync(stream.fileno())
        if temporary.read_text(encoding="utf-8") != body:
            raise SystemExit("REFUSED: driver v48 temporary readback")
        os.replace(temporary, TARGET)
    if TARGET.read_text(encoding="utf-8") != body:
        raise SystemExit("REFUSED: driver v48 final readback")
    print("driver v48 sha256", hashlib.sha256(TARGET.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
