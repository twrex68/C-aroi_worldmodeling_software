#!/usr/bin/env python3
# REUSE CHECK: Stage D v53 already owns optional pit tracing and tile jobs.
# Repair that worker boundary in the same producer line; no new runner or math.
"""Parent-pinned repair of Stage D's absent pit-trace worker contract."""

import hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
SOURCE = HERE / "l3_mountain_lem_v53.py"
TARGET = HERE / "l3_mountain_lem_v54.py"
EXPECTED = "aa921ab6663ae2c1b45bd1848c02a25d4fa9c67c22ab417592849b938407766c"


def main():
    raw = SOURCE.read_bytes()
    if hashlib.sha256(raw).hexdigest() != EXPECTED:
        raise SystemExit("REFUSED v54: parent hash changed")
    body = raw.decode("utf-8").replace("\r\n", "\n")
    old = "                  for p in job.get('pit_trace_points', [])\n"
    new = "                  for p in (job.get('pit_trace_points') or [])\n"
    if body.count(old) != 1:
        raise SystemExit("REFUSED v54: optional pit-trace patch point changed")
    body = body.replace(old, new, 1)
    lead = "#!/usr/bin/env python3\n"
    if not body.startswith(lead):
        raise SystemExit("REFUSED v54: header changed")
    body = body.replace(lead,
        lead + "# REUSE CHECK: Stage D v53 already owns optional pit tracing and tile jobs.\n"
        "# Repair the no-trace worker boundary in the same line; no terrain math change.\n", 1)
    TARGET.write_text(body, encoding="utf-8", newline="\n")
    print(TARGET, hashlib.sha256(TARGET.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
