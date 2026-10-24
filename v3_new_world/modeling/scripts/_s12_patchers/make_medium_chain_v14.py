"""Correct the held chain's per-stage completion lineage metadata.

REUSE CHECK: searched the code inventory, generation registry, S13 handoff,
current runner, c1_tracked_run_v2.py and cearoi_provenance_v1.py. Extend
c1_s12_medium_chain_v13.py: its COMPLETE writer falsely labels every stage
as fjord regions and discards seeds already harvested by the tracker. The
tracker remains the source of recorded seeds; no parallel recorder is added.
"""
from hashlib import sha256
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]
SOURCE = SCRIPTS / "c1_s12_medium_chain_v13.py"
TARGET = SCRIPTS / "c1_s12_medium_chain_v14.py"
EXPECTED = "0261b463e84c6d7aab3c21fc8c1f12d8c17c4f8879f0e2152ec797e4c71bb04e"


def replace_once(text, old, new):
    if text.count(old) != 1:
        raise SystemExit(f"REFUSED: v13 anchor count {text.count(old)} for {old[:72]!r}")
    return text.replace(old, new)


def main():
    raw = SOURCE.read_bytes()
    if sha256(raw).hexdigest() != EXPECTED:
        raise SystemExit("REFUSED: v13 parent differs from pinned source")
    text = raw.decode("utf-8").replace("\r\n", "\n")
    text = replace_once(text,
        "c1_s12_medium_chain_v13.py — held plains input closure from v12.",
        "c1_s12_medium_chain_v14.py — held exact stage completion lineage from v13.")
    text = replace_once(text,
        '''    if len(outputs) < 2:
        raise SystemExit(f"STOPPED: no producer output in {out_dir}")
    return outputs''',
        '''    if len(outputs) < 2:
        raise SystemExit(f"STOPPED: no producer output in {out_dir}")
    seeds = rec.get("seeds", {})
    if not isinstance(seeds, dict):
        raise SystemExit(f"STOPPED: provenance seeds are malformed in {p}")
    return outputs, seeds''')
    text = replace_once(text,
        '''        outputs = _outputs_from_provenance(out_dir, cmd)''',
        '''        outputs, seeds = _outputs_from_provenance(out_dir, cmd)''')
    text = replace_once(text,
        '''            input_hashes=inputs, code_hashes=code, parameters={"command": cmd}, seeds=None,
            output_hashes=outputs, shapes={}, completed_stages=[name],
            dependency_bundle={"scope": "fjord-regions districts branch plus exact native partition, transform, runtime and code closure",
                               "closed_stage": "fjord_regions"},''',
        '''            input_hashes=inputs, code_hashes=code, parameters={"command": cmd}, seeds=seeds,
            output_hashes=outputs, shapes={}, completed_stages=[name],
            dependency_bundle={"scope": "source-checked exact branch inputs, runtime and local code closure",
                               "closed_stage": name},''')
    if TARGET.exists():
        if TARGET.read_text(encoding="utf-8") != text:
            raise SystemExit("REFUSED: v14 target exists with different content")
    else:
        TARGET.write_text(text, encoding="utf-8", newline="\n")
    print(f"v14 sha256 {sha256(TARGET.read_bytes()).hexdigest()}")


if __name__ == "__main__":
    main()
