"""Register the five retained Carrand pilot packs for the generic Stage C loader.

The old manifests and payload bytes stay unchanged. This adapter only records
the explicit 500 m floor and 8,424 m cap used by the preserved pilot operator.
"""
import argparse
import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
PACKS = ROOT / "ChatGPT/world_model/evidence/carrand_source_carry_v3.work"
NAMES = ("carrand_shore", "wuran_shore", "osul_shore", "saral_shore", "carrand_feature_shore")


def sha256(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def register(write=False):
    records = []
    for name in NAMES:
        original = PACKS / f"{name}_support.json"
        derived = PACKS / f"{name}_terrain_source_support.json"
        old = json.loads(original.read_text(encoding="utf-8"))
        if old["schema"] != "carrand-source-window-pack-v1":
            raise ValueError(f"Unexpected source schema: {original}")
        payload = (PACKS / old["payload"]["path"]).resolve()
        if payload.parent != PACKS.resolve() or sha256(payload) != old["payload"]["sha256"]:
            raise ValueError(f"Payload identity mismatch: {payload}")
        new = dict(old, schema="terrain-source-window-pack-v1", land_floor_m=500.0,
                   height_cap_m=8424.0, derived_from={"path": original.name, "sha256": sha256(original)})
        encoded = (json.dumps(new, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
        if derived.exists():
            if derived.read_bytes() != encoded:
                raise ValueError(f"Registered manifest changed: {derived}")
        elif write:
            derived.write_bytes(encoded)
        records.append({"name": name, "original": str(original.relative_to(ROOT)),
                        "registered": str(derived.relative_to(ROOT)), "payload_sha256": sha256(payload),
                        "written": write and derived.exists()})
    return records


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true", help="create missing derived manifests; never replace existing ones")
    args = ap.parse_args()
    print(json.dumps(register(args.write), indent=2))
