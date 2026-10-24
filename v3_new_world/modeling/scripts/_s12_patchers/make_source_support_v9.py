"""Close post-table/pre-completion native import recovery in the same line.

REUSE CHECK: searched code_inventory.csv, source-support v7-v8, Stage C v28,
tracked-run v2 and held runner v23. v8's retained-source restart already
owns partial scratch. It refuses a final Stage C table even when the host
crashed before tracked provenance or COMPLETE. Extend its verification and
archive rule; do not create another importer or tracker. See integration record.
"""
from hashlib import sha256
import os
from pathlib import Path


SCRIPTS = Path(__file__).resolve().parents[1]
SOURCE = SCRIPTS / "l3_source_support_v8.py"
TARGET = SCRIPTS / "l3_source_support_v9.py"
EXPECTED = "1a3eb7d4844ceb291eff571e49e73bc39399d91bb0f29b5a26a00a0c28c1cf01"


def replace_once(body, old, new):
    if body.count(old) != 1:
        raise SystemExit(f"REFUSED: expected one occurrence of {old[:70]!r}")
    return body.replace(old, new, 1)


def main():
    raw = SOURCE.read_bytes()
    if sha256(raw).hexdigest() != EXPECTED:
        raise SystemExit("REFUSED: support v8 differs from pinned parent")
    body = raw.decode("utf-8").replace("\r\n", "\n")
    body = replace_once(body,
        '''def prepare_verified_native_retry(project_root, work_dir, output_dir,
                                  field_name, table_name):''',
        '''def prepare_verified_native_retry(project_root, work_dir, output_dir,
                                  field_name, table_name, profile_sha256,
                                  producer_name):''')
    body = replace_once(body,
        '''            or not table_name.endswith('.json') or '/' in table_name or '\\\\' in table_name):''',
        '''            or not table_name.endswith('.json') or '/' in table_name or '\\\\' in table_name
            or len(profile_sha256) != 64 or not producer_name.endswith('.py')
            or '/' in producer_name or '\\\\' in producer_name):''')
    body = replace_once(body,
        '''    if out.exists() and (out / table_name).exists():
        raise ValueError('Native field has a final table; use a new generation')
    if work.exists() and any(p.name not in ('field.bin', 'field.tmp.npz')''',
        '''    if out.exists() and any((out / name).exists() for name in
                            ('COMPLETE.json', 'ACCEPTANCE.json', 'MOVED_TO_F.json')):
        raise ValueError('Native field has a completion or acceptance record')
    final_table = out.exists() and (out / table_name).is_file()
    verified_final = False
    if final_table:
        try:
            report = json.loads((out / table_name).read_text(encoding='utf-8'))
            import_record = report['verified_native_import']
            field = out / field_name
            verified_final = (
                report['producer'] == producer_name
                and report['generation'] == out.name
                and report['source_pre_fit'] is True
                and report['terrain_complete'] is False
                and report['inputs']['verified_native_profile_sha256'] == profile_sha256
                and import_record['terrain_complete'] is False
                and field.is_file() and not field.is_symlink()
                and _identity(field) == import_record['npz_sha256'])
        except (KeyError, TypeError, ValueError, OSError, json.JSONDecodeError):
            verified_final = False
        if not verified_final:
            raise ValueError('Native final table or field cannot be verified for retry')
    if work.exists() and any(p.name not in ('field.bin', 'field.tmp.npz')''')
    body = replace_once(body,
        '''    if out.exists() and any(p.name not in (field_name, table_name + '.tmp')
                            or p.is_symlink() or not p.is_file() for p in out.iterdir()):''',
        '''    allowed_output = {field_name, table_name + '.tmp'}
    if verified_final:
        allowed_output.update((table_name, 'PROVENANCE.json', 'COMPLETE.json.tmp'))
    if out.exists() and any(p.name not in allowed_output
                            or p.is_symlink() or not p.is_file() for p in out.iterdir()):''')
    body = replace_once(body,
        '''    pending = [p for p in prior if (p / 'work').is_dir()
               and not (p / 'RETAINED_ATTEMPT.json').exists()]''',
        '''    pending = [p for p in prior if (p / 'work').is_dir()
               and not (p / 'work').is_symlink()
               and not (p / 'RETAINED_ATTEMPT.json').exists()]''')
    body = replace_once(body,
        '''    elif work.exists():
        used = {int(p.name[-4:]) for p in prior}''',
        '''    elif work.exists() or verified_final:
        used = {int(p.name[-4:]) for p in prior}''')
    body = replace_once(body,
        '''    temporary = archive / 'RETAINED_ATTEMPT.json.tmp'
    with temporary.open('w', encoding='utf-8') as stream:''',
        '''    temporary = next((archive / f'RETAINED_ATTEMPT.json.tmp.{i:04d}'
                      for i in range(1, 10000)
                      if not (archive / f'RETAINED_ATTEMPT.json.tmp.{i:04d}').exists()), None)
    if temporary is None:
        raise ValueError('Native retry manifest temp names exhausted')
    with temporary.open('x', encoding='utf-8') as stream:''')
    body = replace_once(body,
        '''                       retained_output=(archive / 'output').exists()), stream, indent=2)''',
        '''                       retained_output=(archive / 'output').exists(),
                       verified_final_table=bool(verified_final),
                       selected_profile_sha256=profile_sha256,
                       selected_producer=producer_name), stream, indent=2)''')
    if TARGET.exists() and TARGET.read_text(encoding="utf-8") != body:
        raise SystemExit("REFUSED: support v9 exists with different content")
    if not TARGET.exists():
        temporary = TARGET.with_name(TARGET.name + ".tmp")
        with temporary.open("x", encoding="utf-8", newline="\n") as stream:
            stream.write(body)
            stream.flush()
            os.fsync(stream.fileno())
        if temporary.read_text(encoding="utf-8") != body:
            raise SystemExit("REFUSED: support v9 temporary write failed readback")
        os.replace(temporary, TARGET)
    if TARGET.read_text(encoding="utf-8") != body:
        raise SystemExit("REFUSED: support v9 final write failed readback")
    print("support v9 sha256", sha256(TARGET.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
