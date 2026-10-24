"""Preflight post-table recovery before tracked provenance snapshot.

REUSE CHECK: searched held medium-chain v20-v23, tracked-run v2,
source-support v8-v9 and Stage C v28-v29. v23 already archives partial
native work before tracked-run snapshots. Extend that same preflight to
verified final-table states lacking COMPLETE; keep completed/accepted
generations on the normal gate path. The runner remains disabled.
"""
from hashlib import sha256
import os
from pathlib import Path


SCRIPTS = Path(__file__).resolve().parents[1]
SOURCE = SCRIPTS / "c1_s12_medium_chain_v23.py"
TARGET = SCRIPTS / "c1_s12_medium_chain_v24.py"
EXPECTED = "a688e79be61532977f00a6ee9bef7c6a7a9d40f80a344eb5a55e461d12041086"


def replace_once(body, old, new):
    if body.count(old) != 1:
        raise SystemExit(f"REFUSED: expected one occurrence of {old[:70]!r}")
    return body.replace(old, new, 1)


def main():
    raw = SOURCE.read_bytes()
    if sha256(raw).hexdigest() != EXPECTED:
        raise SystemExit("REFUSED: runner v23 differs from pinned parent")
    body = raw.decode("utf-8").replace("\r\n", "\n")
    old = "l3_uplift_field_v28.py"
    if body.count(old) != 4:
        raise SystemExit("REFUSED: unexpected native Stage C selector count")
    body = body.replace(old, "l3_uplift_field_v29.py")
    body = replace_once(body,
        '''                import l3_source_support_v8 as NATIVE_RECOVERY
                retained = NATIVE_RECOVERY.prepare_verified_native_retry(
                    PV.PROJECT, work_native, out_dir,
                    f"{s}_uplift_field.npz", final_table.name)''',
        '''                import l3_source_support_v9 as NATIVE_RECOVERY
                source_profile = (HERE / _one_flag(cmd, "--verified-native-source", True)).resolve()
                retained = NATIVE_RECOVERY.prepare_verified_native_retry(
                    PV.PROJECT, work_native, out_dir,
                    f"{s}_uplift_field.npz", final_table.name,
                    PV.sha256(source_profile), cmd[0])''')
    body = replace_once(body,
        '''            if work_native.exists() or (out_dir.exists() and not final_table.exists()):''',
        '''            if not (out_dir / "COMPLETE.json").exists() and (work_native.exists() or out_dir.exists()):''')
    body = body.replace("Stage C v28: exact verified native source import with retained-source restart",
                        "Stage C v29: exact verified native source import with verified retained-source restart")
    if TARGET.exists() and TARGET.read_text(encoding="utf-8") != body:
        raise SystemExit("REFUSED: runner v24 exists with different content")
    if not TARGET.exists():
        temporary = TARGET.with_name(TARGET.name + ".tmp")
        with temporary.open("x", encoding="utf-8", newline="\n") as stream:
            stream.write(body)
            stream.flush()
            os.fsync(stream.fileno())
        if temporary.read_text(encoding="utf-8") != body:
            raise SystemExit("REFUSED: runner v24 temporary write failed readback")
        os.replace(temporary, TARGET)
    if TARGET.read_text(encoding="utf-8") != body:
        raise SystemExit("REFUSED: runner v24 final write failed readback")
    print("runner v24 sha256", sha256(TARGET.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
