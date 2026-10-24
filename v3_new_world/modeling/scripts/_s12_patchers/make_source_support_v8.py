"""Retain an interrupted native-field attempt and permit same-command restart.

REUSE CHECK: searched code_inventory.csv, source-support v1-v7, Stage C v27,
medium-chain recovery and stitch tile saves. v7 already assembles/reads back
the field but refuses its own partial work directory on retry. Extend that
line with a narrow, source-preserving recovery preflight. The source tiles
remain immutable. See CODE_INTEGRATION_RECORD_2026-10-19.md.
"""
from hashlib import sha256
from pathlib import Path


SCRIPTS = Path(__file__).resolve().parents[1]
SOURCE = SCRIPTS / "l3_source_support_v7.py"
TARGET = SCRIPTS / "l3_source_support_v8.py"
EXPECTED = "0fde98abe16da755788a184008448d088a19bb4606bcde16a16dc07a10f88491"


APPEND = r'''


def prepare_verified_native_retry(project_root, work_dir, output_dir,
                                  field_name, table_name):
    """Archive partial scratch/output, then let the same command restart.

    This is a retained-source restart, not an incremental checkpoint. The
    bounded host cost and retry policy must be accepted before a full import.
    No previous attempt is deleted or overwritten.
    """
    root = Path(project_root).resolve()
    work, out = Path(work_dir), Path(output_dir)
    if (not root.is_dir() or work.is_symlink() or out.is_symlink()
            or work.parent.resolve() != out.parent.resolve()
            or not work.parent.resolve().is_relative_to(root)
            or work.resolve() == out.resolve()
            or not field_name.endswith('.npz') or '/' in field_name or '\\' in field_name
            or not table_name.endswith('.json') or '/' in table_name or '\\' in table_name):
        raise ValueError('Native retry paths outside project or unsafe')
    if work.exists() and not work.is_dir():
        raise ValueError('Native retry work path is not a directory')
    if out.exists() and not out.is_dir():
        raise ValueError('Native retry output path is not a directory')
    if out.exists() and (out / table_name).exists():
        raise ValueError('Native field has a final table; use a new generation')
    if work.exists() and any(p.name not in ('field.bin', 'field.tmp.npz')
                             or p.is_symlink() or not p.is_file() for p in work.iterdir()):
        raise ValueError('Native retry work has unrecognised content')
    if out.exists() and any(p.name not in (field_name, table_name + '.tmp')
                            or p.is_symlink() or not p.is_file() for p in out.iterdir()):
        raise ValueError('Native retry output has unrecognised content')

    prefix = '_recovery_' + out.name + '_verified_native_'
    prior = sorted(p for p in out.parent.glob(prefix + '[0-9][0-9][0-9][0-9]')
                   if p.is_dir() and not p.is_symlink())
    # A crash between the two renames leaves work inside an unfinished archive.
    # Finish that pair on the next identical invocation before restarting.
    pending = [p for p in prior if (p / 'work').is_dir()
               and not (p / 'RETAINED_ATTEMPT.json').exists()]
    if not work.exists() and pending:
        archive = pending[-1]
        if out.exists() and (archive / 'output').exists():
            raise ValueError('Native retry has another partial output')
    elif not work.exists() and not out.exists():
        return None
    elif work.exists():
        used = {int(p.name[-4:]) for p in prior}
        index = next((i for i in range(1, 10000) if i not in used), None)
        if index is None:
            raise ValueError('Native retry archive count exhausted')
        archive = out.parent / f'{prefix}{index:04d}'
        archive.mkdir()
    else:
        raise ValueError('Native retry output exists without recoverable work')
    if not archive.resolve().is_relative_to(root):
        raise ValueError('Native retry archive outside project')
    if work.exists():
        work.rename(archive / 'work')
    if out.exists():
        out.rename(archive / 'output')
    manifest = archive / 'RETAINED_ATTEMPT.json'
    temporary = archive / 'RETAINED_ATTEMPT.json.tmp'
    with temporary.open('w', encoding='utf-8') as stream:
        json.dump(dict(schema='verified-native-retained-attempt-v1',
                       work=str(work), output=str(out),
                       restart='rebuild from immutable verified source tiles',
                       retained_work=(archive / 'work').exists(),
                       retained_output=(archive / 'output').exists()), stream, indent=2)
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(temporary, manifest)
    return archive
'''


def main():
    raw = SOURCE.read_bytes()
    if sha256(raw).hexdigest() != EXPECTED:
        raise SystemExit("REFUSED: support v7 differs from pinned parent")
    body = raw.decode("utf-8").replace("\r\n", "\n") + APPEND
    if TARGET.exists() and TARGET.read_text(encoding="utf-8") != body:
        raise SystemExit("REFUSED: support v8 exists with different content")
    TARGET.write_text(body, encoding="utf-8", newline="\n")
    print("support v8 sha256", sha256(TARGET.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
