"""Restart an interrupted verified native Stage C import from retained tiles.

REUSE CHECK: searched code_inventory.csv, Stage C v26-v27, source-support
v7-v8 and runner v21. v27 already imports the approved field exactly but
cannot rerun when its scratch survives a crash. Extend its opt-in branch;
the default Stage C recipe is unmodified. See CODE_INTEGRATION_RECORD.
"""
from hashlib import sha256
from pathlib import Path


SCRIPTS = Path(__file__).resolve().parents[1]
SOURCE = SCRIPTS / "l3_uplift_field_v27.py"
TARGET = SCRIPTS / "l3_uplift_field_v28.py"
EXPECTED = "61faf9117623ca31f563171dfbb7ab3f0092429788b328007eae81ed079ba6a5"


def replace_once(body, old, new):
    if body.count(old) != 1:
        raise SystemExit(f"REFUSED: expected one occurrence of {old[:70]!r}")
    return body.replace(old, new, 1)


def main():
    raw = SOURCE.read_bytes()
    if sha256(raw).hexdigest() != EXPECTED:
        raise SystemExit("REFUSED: Stage C v27 differs from pinned parent")
    body = raw.decode("utf-8").replace("\r\n", "\n")
    body = replace_once(body, "import l3_source_support_v7 as NATIVE_SOURCE",
                        "import l3_source_support_v8 as NATIVE_SOURCE")
    body = replace_once(body,
        '''        out = Path(a.out).resolve()
        work = out.parent / f"_work_{out.name}_verified_native"
        with np.load(part_file, allow_pickle=False) as partition:''',
        '''        out = Path(a.out).resolve()
        if not out.is_relative_to(root):
            raise SystemExit("REFUSED v28: native output outside project")
        work = out.parent / f"_work_{out.name}_verified_native"
        retained_retry = NATIVE_SOURCE.prepare_verified_native_retry(
            root, work, out, f"{a.slug}_uplift_field.npz",
            f"{a.slug}_uplift_table.json")
        with np.load(part_file, allow_pickle=False) as partition:''')
    body = replace_once(body,
        '''                      verified_native_profile_sha256=NATIVE_SOURCE._identity(profile)),
                      verified_native_import=source_import,''',
        '''                      verified_native_profile_sha256=NATIVE_SOURCE._identity(profile)),
                      retained_retry_archive=(str(retained_retry.relative_to(root)) if retained_retry else None),
                      verified_native_import=source_import,''')
    if TARGET.exists() and TARGET.read_text(encoding="utf-8") != body:
        raise SystemExit("REFUSED: Stage C v28 exists with different content")
    TARGET.write_text(body, encoding="utf-8", newline="\n")
    print("Stage C v28 sha256", sha256(TARGET.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
