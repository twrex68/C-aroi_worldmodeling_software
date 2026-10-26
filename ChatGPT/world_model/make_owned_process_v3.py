"""Extend the installed Windows owner for a checked Stage D work-directory retry.

REUSE CHECK: owned_process_v2 already owns the Windows job, limits, exclusive
report lock and stopped-job reconciliation. Stage D v56 already owns durable
tile/partial checkpoints. Extend that owner in place; no second supervisor.
The caller must verify every retained checkpoint and the frozen command before
using --resume-work. This owner only enforces resource and process limits.
"""
import ast
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "owned_process_v2.py"
TARGET = HERE / "owned_process_v3.py"
EXPECTED = "84079dcf35267c8c3528f366016207c5e14532717889583a9ed99856545e6bd8"


def once(body, old, new):
    if body.count(old) != 1:
        raise SystemExit("REFUSED: owner v2 edit site changed: " + old[:80])
    return body.replace(old, new, 1)


def main():
    raw = SOURCE.read_bytes()
    if sha256(raw).hexdigest() != EXPECTED:
        raise SystemExit("REFUSED: owner v2 differs from pinned parent")
    body = raw.decode("utf-8").replace("\r\n", "\n")
    body = once(body, '"""owned_process_v2: v1 plus stopped-job record reconciliation.',
                '"""owned_process_v3: v2 plus checked retained-work entry for Stage D.\n'
                'REUSE CHECK: v2 owns jobs, limits and stopped-state records.\n'
                'The caller verifies retained tile identities before --resume-work.\n\n'
                'owned_process_v2: v1 plus stopped-job record reconciliation.')
    body = once(body,
                '    ap.add_argument("--report", required=True, help="fresh stem; .start.json and .result.json are created")',
                '    ap.add_argument("--report", required=True, help="fresh stem; .start.json and .result.json are created")\n'
                '    ap.add_argument("--resume-work", action="store_true", help="caller-verified retained Stage D work; output/report remain fresh")')
    body = once(body,
                '    if work == out or work.parent != out.parent or work.exists() or out.exists():\n'
                '        ap.error("fresh sibling work and output paths required")',
                '    if work == out or work.parent != out.parent or out.exists():\n'
                '        ap.error("work/output must be siblings and output fresh")\n'
                '    if a.resume_work:\n'
                '        if not work.is_dir() or work.is_symlink() or not any(work.iterdir()):\n'
                '            ap.error("resume needs nonempty retained work directory")\n'
                '    elif work.exists():\n'
                '        ap.error("fresh work directory required without --resume-work")')
    body = once(body,
                '                 project=str(project), cwd=str(cwd), work=str(work), out=str(out),',
                '                 project=str(project), cwd=str(cwd), work=str(work), out=str(out),\n'
                '                 resume_work=bool(a.resume_work),')
    body = once(body,
                '            with WindowsJob(memory_bytes=a.memory_bytes, process_limit=4,',
                '            with WindowsJob(memory_bytes=a.memory_bytes, process_limit=max(4, a.cpu_count + 4),')
    ast.parse(body, filename=str(TARGET))
    if TARGET.exists():
        if TARGET.read_text(encoding="utf-8") != body:
            raise SystemExit("REFUSED: owner v3 exists with different content")
    else:
        with TARGET.open("x", encoding="utf-8", newline="\n") as stream:
            stream.write(body)
            stream.flush()
    print(sha256(TARGET.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
