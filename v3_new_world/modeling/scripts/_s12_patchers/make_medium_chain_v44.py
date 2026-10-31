"""Mitigate Earth-reference audit F1 before compute; frozen v43 is preserved.

This is an explicit hold, not the missing comparator implementation. All terrain
families require 6–12 qualified Earth examples per affected subclass before and
after shaping. Final fine terrain is retained at 250 m physical resolution.
Neither a handwritten receipt nor a larger compute allowance removes this hold.
"""
from pathlib import Path
import hashlib
import sys

HERE = Path(__file__).resolve().parents[1]
PARENT_SHA256 = "fb1883edd01e007f0485a830565a6ad5bb844442e6b6db4ea9d6135011c1e25b"
HOLD = '''

def _require_qualified_earth_workflow():
    # ALL terrain types/families: 6–12 varied, qualified Earth examples per
    # affected subclass must seed adapted structure and support real pre/post
    # comparisons. No exact copies. Preserve 250 m data through downstream/export.
    # Audit F1: v43 has no post-comparison producer. Refuse BEFORE scientific work.
    # No flag/receipt bypass: a later version must qualify the real lifecycle.
    raise SystemExit("EARTH_WORKFLOW_HOLD: post-comparison execution and native "
                     "250 m workflow are not qualified; no producer launched")


if __name__ == "__main__":
    _require_qualified_earth_workflow()
'''


def render():
    raw = (HERE / "c1_s12_medium_chain_v43.py").read_bytes()
    if hashlib.sha256(raw).hexdigest() != PARENT_SHA256:
        raise ValueError("frozen v43 parent hash mismatch")
    source = raw.decode("utf-8")
    newline = "\r\n" if "\r\n" in source else "\n"
    source = source.replace("\r\n", "\n")
    anchor = "import cearoi_provenance_v1 as PV\n"
    if source.count(anchor) != 1:
        raise ValueError("ambiguous import anchor")
    source = source.replace(anchor, HOLD + "\n" + anchor, 1)
    for entry in ("main", "_downstream_review"):
        anchor = f"def {entry}():\n"
        if source.count(anchor) != 1:
            raise ValueError(f"ambiguous {entry} anchor")
        source = source.replace(anchor, anchor + "    _require_qualified_earth_workflow()\n", 1)
    return source.replace("\n", newline).encode("utf-8")


if __name__ == "__main__":
    if sys.argv[1:] != ["--install"]:
        raise SystemExit("usage: make_medium_chain_v44.py --install")
    dest = HERE / "c1_s12_medium_chain_v44.py"
    expected = render()
    if dest.exists():
        if dest.read_bytes() != expected:
            raise SystemExit("refusing to overwrite a different v44")
    else:
        with dest.open("xb") as stream:
            stream.write(expected)
    print(hashlib.sha256(expected).hexdigest())
