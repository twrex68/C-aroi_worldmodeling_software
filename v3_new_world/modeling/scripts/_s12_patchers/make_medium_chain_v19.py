"""Reject a silently ignored fjord mask with the wrong sheet shape.

REUSE CHECK (19 October 2026): the code inventory, handoff and source-selected
interiors masks were checked against c1_s12_medium_chain_v18.py. V18 already
binds the fjord mask file but the existing producer ignores it on shape
mismatch. Extend that same runner with a header-only shape check; no parallel
mask loader or terrain producer is created.
"""
from hashlib import sha256
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]
SOURCE = SCRIPTS / "c1_s12_medium_chain_v18.py"
TARGET = SCRIPTS / "c1_s12_medium_chain_v19.py"
EXPECTED = "90df302ced44f86b0f80f0a9e712be33fc114f3ccf95a87670af8bc698028294"


def replace_once(body, old, new):
    if body.count(old) != 1:
        raise SystemExit(f"REFUSED: v18 anchor count {body.count(old)} for {old[:72]!r}")
    return body.replace(old, new)


def main():
    raw = SOURCE.read_bytes()
    if sha256(raw).hexdigest() != EXPECTED:
        raise SystemExit("REFUSED: v18 parent differs from pinned source")
    body = raw.decode("utf-8").replace("\r\n", "\n")
    body = replace_once(body,
        "c1_s12_medium_chain_v18.py — held post-plains source and predecessor closure from v17.",
        "c1_s12_medium_chain_v19.py — held fjord-mask shape guard from v18.")
    body = replace_once(body,
        "import argparse, ast, hashlib, importlib.metadata, json, os, subprocess, sys, time, zipfile",
        "import argparse, ast, hashlib, importlib.metadata, json, os, struct, subprocess, sys, time, zipfile")
    body = replace_once(body,
        '''    def geometry():
        if slug == contract["polar_slug"]:''',
        '''    def npz_shape(path, key):
        try:
            with zipfile.ZipFile(path) as archive, archive.open(f"{key}.npy") as stream:
                magic = stream.read(8)
                if magic[:6] != b"\\x93NUMPY" or magic[6] not in (1, 2, 3):
                    raise ValueError("unsupported NPY header")
                nbytes = 2 if magic[6] == 1 else 4
                size = struct.unpack("<H" if nbytes == 2 else "<I", stream.read(nbytes))[0]
                header = ast.literal_eval(stream.read(size).decode("latin1"))
                return tuple(header["shape"])
        except (OSError, KeyError, ValueError, SyntaxError, zipfile.BadZipFile) as exc:
            raise SystemExit(f"HOLD: unreadable {key} mask header in {path}: {exc}") from exc

    def geometry():
        if slug == contract["polar_slug"]:''')
    body = replace_once(body,
        '''        unique_glob(partition, "*_partition.npz", f"{slug}_partition.npz")
        fjord = arg_path("--fjord-mask")''',
        '''        part_file = unique_glob(partition, "*_partition.npz", f"{slug}_partition.npz")
        full_shape = npz_shape(part_file, "cls")
        fjord = arg_path("--fjord-mask")''')
    body = replace_once(body,
        '''                if f"{slug}.npy" not in archive.namelist():
                    raise SystemExit(f"HOLD: fjord mask has no {slug} key")''',
        '''                if f"{slug}.npy" not in archive.namelist():
                    raise SystemExit(f"HOLD: fjord mask has no {slug} key")
            if npz_shape(fjord, slug) != full_shape:
                raise SystemExit(f"HOLD: fjord mask shape differs from partition for {slug}")''')
    if TARGET.exists():
        if TARGET.read_text(encoding="utf-8") != body:
            raise SystemExit("REFUSED: v19 target exists with different content")
    else:
        TARGET.write_text(body, encoding="utf-8", newline="\n")
    print(f"v19 sha256 {sha256(TARGET.read_bytes()).hexdigest()}")


if __name__ == "__main__":
    main()
