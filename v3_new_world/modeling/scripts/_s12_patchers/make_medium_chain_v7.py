"""Select the source-cited S13/Carrand next-version producers in the held chain.

REUSE CHECK (18 October 2026): searched the code inventory, generation
registry, production scripts, S13 handoff, LP reuse check and bounded source
carry proofs. Closest assets: medium chain v6 (extended here), the installed
S13 C25/D43/seam7/glacial9 producers, and their same-line C26/D44/glacial10/
plains10/integrity6 successors. No new pipeline or model algorithm is made.
The next-version commands are planning candidates; the launch hold remains.
"""
from hashlib import sha256
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]
SOURCE = SCRIPTS / "c1_s12_medium_chain_v6.py"
TARGET = SCRIPTS / "c1_s12_medium_chain_v7.py"
EXPECTED = "3ef4c84149e04508cc0449030ccfdb2d1d54a3ad545ea657deb90231b041fde5"
INVALID_TARGET = "c78fa56f8c7fc6060b5c47fb26114509ea61d6c222bb8951001e8829a05f299e"


def replace_once(text, old, new):
    if text.count(old) != 1:
        raise SystemExit(f"REFUSED: v6 anchor count {text.count(old)} for {old[:70]!r}")
    return text.replace(old, new)


def main():
    raw = SOURCE.read_bytes()
    if sha256(raw).hexdigest() != EXPECTED:
        raise SystemExit("REFUSED: v6 parent differs from pinned source")
    text = raw.decode("utf-8").replace("\r\n", "\n")
    text = replace_once(text,
        'c1_s12_medium_chain_v6.py — exact first-stage source closure of held v5.',
        'c1_s12_medium_chain_v7.py — held S13/Carrand command selection from v6.')
    text = replace_once(text,
        'RUN_ENABLED = False  # only first-stage closure is audited; committed producer work remains held',
        'RUN_ENABLED = False  # S13/Carrand command selection is unqualified; no producer launch or reuse')
    text = replace_once(text,
        'c_args = A["stageC"]["args"] + (["--fjord-regions", FR] if fj else []) + \\',
        'c_args = A["stageC"]["args"] + (["--fjord-regions", FR] if fj else []) + ["--stamp-base-rise"] + \\')
    for old, new in (
        ("l3_uplift_field_v23.py", "l3_uplift_field_v26.py"),
        ("l3_mountain_lem_v41.py", "l3_mountain_lem_v44.py"),
        ("l3_seam_grade_v6.py", "l3_seam_grade_v7.py"),
        ("l3_glacial_v5.py", "l3_glacial_v10.py"),
        ("l3_plains_stage_v9.py", "l3_plains_stage_v10.py"),
        ("l3_drainage_integrity_v5.py", "l3_drainage_integrity_v6.py"),
    ):
        text = replace_once(text, f'"{old}"', f'"{new}"')
    text = replace_once(text,
        '"Stage C v23: the sheet\'s recorded arguments + the family warp/blend and support taper (D40)"',
        '"Stage C v26: S13 stamp-base-rise plus recorded arguments; source support remains opt-in and held"')
    text = replace_once(text,
        '"Stage D v39: recorded arguments + local erodibility bands + texture-preserving fit (+ G5 fjord detail)"',
        '"Stage D v44: recorded arguments + texture-preserving fit (+ G5 fjord detail); source carry opt-in"')
    text = replace_once(text,
        '"Stage E v5 (recorded arguments)"',
        '"Stage E v10: S13 receiving-water controls require separate author-approved inputs"')
    text = replace_once(text,
        '"Stage F plains v9 (recorded arguments; v9\'s flags off)"',
        '"Stage F plains v10: source-aware floor when a registered carried field is supplied"')
    if TARGET.exists():
        if TARGET.read_text(encoding="utf-8") == text:
            pass
        elif sha256(TARGET.read_bytes()).hexdigest() == INVALID_TARGET:
            TARGET.write_text(text, encoding="utf-8")
        else:
            raise SystemExit("REFUSED: v7 target exists with different content")
    else:
        TARGET.write_text(text, encoding="utf-8")
    print(f"v7 sha256 {sha256(TARGET.read_bytes()).hexdigest()}")


if __name__ == "__main__":
    main()
