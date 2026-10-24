"""Archive partial native Stage C work before the tracked run snapshots it.

REUSE CHECK: searched code_inventory.csv, held runner v20-v22 and tracked-run
v2. Tracked-run v2 records provenance only for new generation directories;
when a partial output exists at its pre-run snapshot, a same-path retry is
not new. Extend the existing runner preflight so source-support v8 retains
that partial attempt before the wrapper starts. No launch hold is lifted.
See CODE_INTEGRATION_RECORD_2026-10-19.md.
"""
from hashlib import sha256
from pathlib import Path


SCRIPTS = Path(__file__).resolve().parents[1]
SOURCE = SCRIPTS / "c1_s12_medium_chain_v22.py"
TARGET = SCRIPTS / "c1_s12_medium_chain_v23.py"
EXPECTED = "4aa7c9cb3bba68f0210a7a610937a8d8ccca11d23831c3dd63925f8bb0b110a9"


def replace_once(body, old, new):
    if body.count(old) != 1:
        raise SystemExit(f"REFUSED: expected one occurrence of {old[:70]!r}")
    return body.replace(old, new, 1)


def main():
    raw = SOURCE.read_bytes()
    if sha256(raw).hexdigest() != EXPECTED:
        raise SystemExit("REFUSED: runner v22 differs from pinned parent")
    body = raw.decode("utf-8").replace("\r\n", "\n")
    body = replace_once(body,
        '''        if out_dir.exists():
            ok, reasons = COMPLETE.stage_reusable(out_dir, inputs, code)''',
        '''        if name == "stageC" and cmd[0] == "l3_uplift_field_v28.py":
            work_native = out_dir.parent / f"_work_{out_dir.name}_verified_native"
            final_table = out_dir / f"{s}_uplift_table.json"
            if work_native.exists() or (out_dir.exists() and not final_table.exists()):
                import l3_source_support_v8 as NATIVE_RECOVERY
                retained = NATIVE_RECOVERY.prepare_verified_native_retry(
                    PV.PROJECT, work_native, out_dir,
                    f"{s}_uplift_field.npz", final_table.name)
                if retained is not None:
                    print(f"== RETAINED interrupted Stage C attempt: {retained}", flush=True)
        if out_dir.exists():
            ok, reasons = COMPLETE.stage_reusable(out_dir, inputs, code)''')
    if TARGET.exists() and TARGET.read_text(encoding="utf-8") != body:
        raise SystemExit("REFUSED: runner v23 exists with different content")
    TARGET.write_text(body, encoding="utf-8", newline="\n")
    print("runner v23 sha256", sha256(TARGET.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
