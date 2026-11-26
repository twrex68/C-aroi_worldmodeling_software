"""Derive the evidence gate entry from the byte-pinned v3 supervisor."""
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parent
PARENT_SHA256 = "2ed833eb2bcbe3d9fb2cfd783015024018502bbb576d2e3812e3c688bcdc71b8"
SITE = b"    if work == out or work.parent != out.parent or out.exists():\n"
CHECK = (
    b'    if report.is_relative_to(project / "ChatGPT/world_model/evidence") or report.is_relative_to(Path(__file__).resolve().parent / "evidence"):\n'
    b'        from .obligations.owner_gate import require_gate_record\n'
    b'        require_gate_record(project, report)\n'
)


def build():
    parent = (HERE / "owned_process_v3.py").read_bytes()
    if sha256(parent).hexdigest() != PARENT_SHA256 or parent.count(SITE) != 1:
        raise ValueError("owner v3 differs from the pinned source")
    return parent.replace(SITE, CHECK + SITE)


if __name__ == "__main__":
    target = HERE / "owned_process_v4.py"
    body = build()
    if target.exists():
        if target.read_bytes() != body:
            raise SystemExit("existing owner v4 differs from its maker")
    else:
        with target.open("xb") as stream:
            stream.write(body)
    print(sha256(body).hexdigest())
