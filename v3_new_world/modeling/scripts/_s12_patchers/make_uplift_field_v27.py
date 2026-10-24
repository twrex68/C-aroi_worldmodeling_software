"""Import an already verified native source into the installed Stage C line.

REUSE CHECK: searched code_inventory.csv, installed Stage C v26/source support
v1-v7, pilot C29 and the full-native Carry exporter/verifiers. C29 uses named
cross-tree imports and reconstructs approved source work; v26's sample-pack
path drops the dense reference and cannot carry the later bank/island edits.
Add an opt-in source import to the same Stage C producer using v7's bounded
assembler. No geography or math is regenerated. See the integration record.
"""
from hashlib import sha256
from pathlib import Path


SCRIPTS = Path(__file__).resolve().parents[1]
SOURCE = SCRIPTS / "l3_uplift_field_v26.py"
TARGET = SCRIPTS / "l3_uplift_field_v27.py"
EXPECTED = "99d849e53c698417b20e471497e93a03133f378c60c68ed23f7d976a4fca3560"


def replace_once(body, old, new):
    if body.count(old) != 1:
        raise SystemExit(f"REFUSED: expected one occurrence of {old[:65]!r}")
    return body.replace(old, new, 1)


def main():
    raw = SOURCE.read_bytes()
    if sha256(raw).hexdigest() != EXPECTED:
        raise SystemExit("REFUSED: Stage C v26 differs from pinned parent")
    body = raw.decode("utf-8").replace("\r\n", "\n")
    body = replace_once(body, "import os\nfrom datetime import date",
                        "import os\nimport sys\nfrom datetime import date")
    body = replace_once(body, "import l3_source_support_v1 as SOURCE",
                        "import l3_source_support_v1 as SOURCE\nimport l3_source_support_v7 as NATIVE_SOURCE")
    body = replace_once(body,
        '    ap.add_argument("--ruled", required=True)\n    ap.add_argument("--atlas", required=True)',
        '    ap.add_argument("--ruled")\n    ap.add_argument("--atlas")')
    body = replace_once(body,
        '    ap.add_argument("--source-support", action="append", default=[], help="Optional registered native window support pack; repeat for disjoint windows, requires downstream carry")',
        '    ap.add_argument("--source-support", action="append", default=[], help="Optional registered native window support pack; repeat for disjoint windows, requires downstream carry")\n    ap.add_argument("--verified-native-source", default=None, help="Exact verified native Stage C source contract; opt-in import, no regeneration")')
    body = replace_once(body,
        '''    a = ap.parse_args()
    if a.island_contract_plain_pin and not (a.island_contract and a.island_contract_plain_share > 0):''',
        '''    a = ap.parse_args()
    if a.verified_native_source is not None:
        # This selected source already contains the approved Stage C fields.
        # Reject every producer-tuning flag instead of silently ignoring it.
        allowed_native = {"--slug", "--part", "--out", "--verified-native-source"}
        unexpected_native = [value for value in sys.argv[1:]
                             if value.startswith("--") and value not in allowed_native]
        if unexpected_native:
            raise SystemExit(f"REFUSED v27: source import cannot ignore producer flags: {unexpected_native}")
        root = PROJECT.resolve()
        profile = Path(a.verified_native_source).resolve()
        if not profile.is_relative_to(root) or not profile.is_file():
            raise SystemExit("REFUSED v27: source profile outside project or missing")
        cfg = json.loads(profile.read_text(encoding="utf-8"))
        if (cfg.get("schema") != "verified-native-stage-c-source-contract-v1"
                or cfg.get("sheet") != a.slug
                or cfg.get("claims", {}).get("approved_source_retained") is not True
                or cfg.get("claims", {}).get("terrain_complete") is not False):
            raise SystemExit("REFUSED v27: verified native source contract")
        def checked(ref):
            path = (root / ref["path"]).resolve()
            if not path.is_relative_to(root) or not path.is_file():
                raise SystemExit("REFUSED v27: source input outside project or missing")
            if NATIVE_SOURCE._identity(path) != ref["sha256"]:
                raise SystemExit("REFUSED v27: source input identity changed")
            return path
        for ref in (cfg["adapter"], cfg["assembler"]):
            checked(ref)
        if checked(cfg["assembler"]) != Path(NATIVE_SOURCE.__file__).resolve():
            raise SystemExit("REFUSED v27: active source assembler differs from contract")
        part_file = checked(cfg["legacy_inputs"]["partition"])
        ref_file = checked(cfg["legacy_inputs"]["reference"])
        if Path(a.part).resolve() != part_file.parent:
            raise SystemExit("REFUSED v27: partition directory differs from verified source")
        rollout = checked(cfg["rollout"])
        reader = NATIVE_SOURCE.VerifiedNativeSource(root, rollout, cfg["rollout"]["sha256"])
        out = Path(a.out).resolve()
        work = out.parent / f"_work_{out.name}_verified_native"
        with np.load(part_file, allow_pickle=False) as partition:
            legacy_reference = np.load(ref_file, mmap_mode="r")
            source_import = NATIVE_SOURCE.assemble_verified_native_field(
                reader, cfg, partition, legacy_reference, work,
                out / f"{a.slug}_uplift_field.npz")
        report = dict(producer=Path(__file__).name, slug=a.slug, generation=out.name,
                      date=str(date.today()), inputs=dict(partition=part_file.parent.name,
                      verified_native_profile=str(profile.relative_to(root)),
                      verified_native_profile_sha256=NATIVE_SOURCE._identity(profile)),
                      verified_native_import=source_import,
                      source_pre_fit=True, grown_raw_overlaid=False,
                      whole_fits_complete=False, terrain_complete=False)
        temporary = out / f"{a.slug}_uplift_table.json.tmp"
        with temporary.open("w", encoding="utf-8") as stream:
            json.dump(report, stream, indent=2)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, out / f"{a.slug}_uplift_table.json")
        print("v27 verified native source imported:",
              {key: source_import[key] for key in ("tiles", "cells", "wet_cells", "island_cells", "seconds")}, flush=True)
        return
    if not a.ruled or not a.atlas:
        ap.error("--ruled and --atlas are required without --verified-native-source")
    if a.island_contract_plain_pin and not (a.island_contract and a.island_contract_plain_share > 0):''')
    if TARGET.exists() and TARGET.read_text(encoding="utf-8") != body:
        raise SystemExit("REFUSED: Stage C v27 exists with different content")
    TARGET.write_text(body, encoding="utf-8", newline="\n")
    print("Stage C v27 sha256", sha256(TARGET.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
