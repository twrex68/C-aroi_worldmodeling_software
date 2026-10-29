"""Opt-in missing-bed completion in the selected full native import branch.

REUSE CHECK: Stage C v34 already validates the source contract and performs
durable import through source-support v9. Source-support v14 extends the same
assembler. Preserve the exact v9 path when the new option is absent.
"""
import hashlib
import os
from pathlib import Path

HERE=Path(__file__).resolve().parents[1]
SOURCE=HERE/'l3_uplift_field_v34.py'
TARGET=HERE/'l3_uplift_field_v35.py'
EXPECTED='f88bb1d99e45b19b1d83eff590e40f45980c0192e9759a1302f24abbe50adcf2'

def main():
    raw=SOURCE.read_bytes()
    assert hashlib.sha256(raw).hexdigest()==EXPECTED
    body=raw.decode().replace('\r\n','\n')
    def replace(old,new):
        nonlocal body
        assert body.count(old)==1, old[:80]
        body=body.replace(old,new,1)
    replace('    a = ap.parse_args()', '''    ap.add_argument("--stamp-bed-completion", default=None,
                    help="hash-bound pre-erosion missing-bed lift; full native derivative only")
    a = ap.parse_args()
    if a.stamp_bed_completion and (not a.verified_native_source or
                                  a.verified_native_window or a.verified_native_windows):
        raise SystemExit("REFUSED: bed completion requires full verified native import")''')
    replace('                          "--max-window-output-bytes"}',
            '                          "--max-window-output-bytes", "--stamp-bed-completion"}')
    replace('        work = out.parent / f"_work_{out.name}_verified_native"', '''        completion = None
        assembler = NATIVE_SOURCE
        if a.stamp_bed_completion:
            import l3_source_support_v14 as assembler
            completion_path = Path(a.stamp_bed_completion).resolve()
            if not completion_path.is_relative_to(root):
                raise SystemExit("REFUSED: bed completion config outside project")
            completion = json.loads(completion_path.read_text(encoding="utf-8"))
            if (completion.get("schema") != "stamp-bed-completion-config-v1"
                    or completion.get("source_profile_sha256") != NATIVE_SOURCE._identity(profile)
                    or checked(completion["assembler"]) != Path(assembler.__file__).resolve()):
                raise SystemExit("REFUSED: bed completion source/producer binding")
            completion["project_root"] = str(root)
            completion["config_sha256"] = NATIVE_SOURCE._identity(completion_path)
        work = out.parent / f"_work_{out.name}_verified_native"''')
    replace('''            source_import = NATIVE_SOURCE.assemble_verified_native_field(
                reader, cfg, partition, legacy_reference, work,
                out / f"{a.slug}_uplift_field.npz")''','''            if completion is None:
                source_import = NATIVE_SOURCE.assemble_verified_native_field(
                    reader, cfg, partition, legacy_reference, work,
                    out / f"{a.slug}_uplift_field.npz")
            else:
                source_import = assembler.assemble_verified_native_field(
                    reader, cfg, partition, legacy_reference, work,
                    out / f"{a.slug}_uplift_field.npz", bed_completion=completion)
                source_import["effective_source_derivative"] = dict(
                    kind="missing-stamp-bed-lift-before-erosion",
                    raw_native_source_unchanged=True,
                    config_sha256=completion["config_sha256"],
                    receipt_location="verified_native_import.bed_completion in this table",
                    design_target_semantics="raw bank/source target retained; unfixed lone constraints use lifted ceiling/lone_target")''')
    body='# REUSE CHECK: v35 extends v34 native selector with opt-in v14 missing-bed lift; see pinned patcher.\n'+body
    if TARGET.exists():
        if TARGET.read_text(encoding='utf-8')!=body:
            previous=HERE/'_scratch/bed_repair_draft_20261029_q1'/TARGET.name
            assert previous.read_bytes()==TARGET.read_bytes(), 'Changed draft not preserved'
            with TARGET.open('w',encoding='utf-8',newline='\n') as f:
                f.write(body);f.flush();os.fsync(f.fileno())
    else:
        with TARGET.open('x',encoding='utf-8',newline='\n') as f:
            f.write(body);f.flush();os.fsync(f.fileno())

if __name__=='__main__': main()
