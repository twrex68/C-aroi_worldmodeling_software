"""Retain the native visual evidence with the LP terrain store."""

import hashlib
import os
import tempfile
from pathlib import Path

from world_model.evidence.wa33.common import POLICY, dispatch, write
from world_model.lp_production_store import publish
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json

HERE = Path(__file__).resolve().parent


def main(args):
    root = Path(os.environ["CEAROI_ROOT"])
    declared.require_inside("lp", [3875, 2450, 5010, 3380], root=root)
    policy = load_json(POLICY)
    store = Path(policy["destination"])
    files = {}
    records = []
    reviews = {}
    for folder in sorted(HERE.glob("readback_r*/out")):
        check = folder / "CHECK.json"
        if not check.is_file():
            continue
        report = load_json(check)
        assert report["status"] == "PASS"
        job = folder.parent.name
        reviews[job] = dict(terrain=report["terrain"], readback_identity=file_identity(check))
        for preview in report["previews"]:
            source = folder / preview["image"]
            target = f"restart/lone-hills/43-32-visual-qa/{job}/{source.name}"
            ident = file_identity(source)
            files[target] = (source, ident)
            records.append(dict(local=source.relative_to(HERE).as_posix(), retained=target,
                                identity=ident, native_yx=preview["native_yx"]))
    assert files
    key = hashlib.sha256("".join(i["identity"]["sha256"] for i in records).encode()).hexdigest()[:12]
    with tempfile.TemporaryDirectory(dir=args.work) as folder:
        receipt = publish(store, f"lone-hills-43-32-shaded-relief-windows-{key}", files,
                          dict(readbacks=reviews, images=records), policy, Path(folder))
    assert all(file_identity(store / name) == identity for name, (_, identity) in files.items())
    write(args.out / "VIEWS.json", dict(status="PASS", release=receipt, original_and_verified_aliases=records))


if __name__ == "__main__":
    dispatch(main)
