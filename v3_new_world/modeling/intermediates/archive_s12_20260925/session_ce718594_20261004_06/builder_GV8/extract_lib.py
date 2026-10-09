"""builder_GV8: robust extraction of single feature objects from the 321 MB control_LPF-b1_full.json without a
full json.load(). The host "intermittently mis-reads" large files (builder_RET's own note, R136.md status); this
re-reads with a hash check (retries on mismatch) before trusting the bytes, then locates one feature's braces by
a string-aware brace counter and json.loads's ONLY that slice (self-validating: a corrupt read fails to parse).
"""
import hashlib
import json
import time
from pathlib import Path

PROJECT = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
# 2026-10-06 update: the project's own S13_compositions copy (sha 41f7f87b..., 2026-10-05 22:35) predates R138
# (the LP 4-lake >=500m raise, AUTHOR_RULINGS_2026-10-06_R138.md); builder_RET's own scratch workspace carries the
# live, R138-updated control (newer mtime, read-only reference, same as every other builder_RET file we read).
RET_LIVE = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\ce718594-4537-439e-87f5-aa6cb1b58c0f\scratchpad\builder_RET\controls\control_LPF-b1_full.json")
CONTROL_PATH = RET_LIVE
EXPECT_SHA256 = "2681883ebfc09e67dfee792a34239d433df86c16fcfa459902c2a928bbec46ac"


def read_verified(path=CONTROL_PATH, expect_sha256=EXPECT_SHA256, tries=5):
    last_err = None
    for attempt in range(tries):
        try:
            data = path.read_bytes()
            got = hashlib.sha256(data).hexdigest()
            if got == expect_sha256:
                return data
            last_err = f"sha256 mismatch on attempt {attempt+1}: got {got}"
        except Exception as e:
            last_err = f"read exception on attempt {attempt+1}: {e!r}"
        time.sleep(0.5)
    raise RuntimeError(f"could not get a verified read of {path} after {tries} tries: {last_err}")


def _find_matching_brace(data, open_idx):
    """data[open_idx] must be b'{'. Returns the index of its matching b'}' (string-aware: ignores braces inside
    JSON string literals, honouring backslash escapes)."""
    assert data[open_idx:open_idx + 1] == b"{"
    depth = 0
    i = open_idx
    in_str = False
    n = len(data)
    while i < n:
        c = data[i:i + 1]
        if in_str:
            if c == b"\\":
                i += 2
                continue
            if c == b'"':
                in_str = False
        else:
            if c == b'"':
                in_str = True
            elif c == b"{":
                depth += 1
            elif c == b"}":
                depth -= 1
                if depth == 0:
                    return i
        i += 1
    raise ValueError("no matching brace found")


def extract_feature(data, feat_id):
    """Returns the parsed dict for the feature whose "id" field exactly equals feat_id. The file also repeats
    feature ids in later audit/summary blocks (e.g. the lp_lake_trim QA list, the unattached-root id list) with a
    different, smaller shape -- those are skipped by requiring "centreline_native" in the parsed object, which only
    the real "features": [...] entries carry. Raises if zero or more than one genuine (centreline-bearing) match
    is found."""
    needle = f'"id": "{feat_id}"'.encode("utf-8")
    hits = []
    start = 0
    while True:
        idx = data.find(needle, start)
        if idx < 0:
            break
        start = idx + 1
        open_idx = data.rfind(b"{", 0, idx)
        close_idx = _find_matching_brace(data, open_idx)
        chunk = data[open_idx:close_idx + 1]
        obj = json.loads(chunk.decode("utf-8"))
        if "centreline_native" in obj:
            hits.append(obj)
    if not hits:
        raise KeyError(f"feature id {feat_id!r} not found as a real (centreline-bearing) feature")
    if len(hits) > 1:
        raise AssertionError(f"feature id {feat_id!r} matches {len(hits)} genuine feature records (expected 1)")
    return hits[0]


def get_header(data):
    """The control file's top-level scalar/short fields, read without parsing the (huge) features array: slice
    up to the byte before '"features": [' and close it as an object missing only that key."""
    idx = data.find(b'"features":')
    head = data[:idx].rstrip().rstrip(b",")
    head = head + b"}"
    return json.loads(head.decode("utf-8"))


if __name__ == "__main__":
    data = read_verified()
    print("verified bytes:", len(data))
    hdr = get_header(data)
    print("header:", json.dumps(hdr, indent=1))
    for fid in ("LP_trunk_1", "LP_trunk_771", "LP_branch_LP_trunk_771_r1"):
        feat = extract_feature(data, fid)
        r136 = feat.get("r136_2c", {})
        print(fid, "kind=", feat["kind"], "floor_depth_m_below_local_upland=", feat.get("floor_depth_m_below_local_upland"),
              "receiving_level_m=", r136.get("receiving_level_m"), "n_pts=", len(feat["centreline_native"]))
