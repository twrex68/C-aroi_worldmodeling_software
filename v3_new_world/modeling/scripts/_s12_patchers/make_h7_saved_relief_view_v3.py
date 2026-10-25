#!/usr/bin/env python3
# REUSE CHECK: The existing scale-correct H7 viewer v2 already plots the
# complete lone and Earth control. Extend its labels, not its visualization.
"""Parent-pinned viewer label repair for any saved one-tile step count."""

import hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parents[1] / "_scratch"
SOURCE = HERE / "h7_saved_relief_view_v2.py"
TARGET = HERE / "h7_saved_relief_view_v3.py"
EXPECTED = "835da1fc08bfd79e93cf5a8289b4794d11de8de9ca58552dded22930a31b5ef2"


def once(body, old, new):
    if body.count(old) != 1:
        raise SystemExit("REFUSED viewer v3: patch point changed: " + old[:60])
    return body.replace(old, new, 1)


def main():
    raw = SOURCE.read_bytes()
    if hashlib.sha256(raw).hexdigest() != EXPECTED:
        raise SystemExit("REFUSED viewer v3: parent hash changed")
    body = raw.decode("utf-8").replace("\r\n", "\n")
    body = once(body, "#!/usr/bin/env python3\n",
        "#!/usr/bin/env python3\n"
        "# REUSE CHECK: Existing H7 physical viewer v2 supplies source, Earth, and\n"
        "# geomorphic panels; v3 reads the stage step count for accurate labels.\n")
    body = once(body, "    fig, axes = plt.subplots(2, 2, figsize=(15, 16))\n",
        "    stage_report = json.loads((a.stage / 'report.json').read_text(encoding='utf-8'))\n"
        "    tile_ledger = stage_report['tile_ledger']\n"
        "    if len(tile_ledger) != 1 or tile_ledger[0].get('steps') is None:\n"
        "        raise SystemExit('REFUSED: viewer requires one completed tile with a saved step count')\n"
        "    step_count = int(tile_ledger[0]['steps'])\n"
        "    fig, axes = plt.subplots(2, 2, figsize=(15, 16))\n")
    body = once(body,
        '    panels = [("LP saved start", heights[0]), ("LP raw after five steps", heights[1]),\n'
        '              ("LP fitted after five steps", heights[2]),\n',
        '    panels = [("LP saved start", heights[0]), (f"LP raw after {step_count} steps", heights[1]),\n'
        '              (f"LP fitted after {step_count} steps", heights[2]),\n')
    body = once(body,
        '    fig.suptitle("H7 diagnostic: where do closed lows appear during the five-step lone test?\\n"\n',
        '    fig.suptitle(f"H7 diagnostic: closed lows after {step_count} model steps\\n"\n')
    body = once(body,
        '    fig.text(.5,.025, "Diagnostic only: H7 form unresolved; five steps are not the full-duration terrain.",\n',
        '    fig.text(.5,.025, "Diagnostic only: H7 form unresolved; this window is not terrain acceptance.",\n')
    TARGET.write_text(body, encoding="utf-8", newline="\n")
    print(TARGET, hashlib.sha256(TARGET.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
