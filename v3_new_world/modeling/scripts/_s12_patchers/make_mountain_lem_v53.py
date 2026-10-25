#!/usr/bin/env python3
# REUSE CHECK: Inspected code inventory, registry, LP handoff, Stage D v52 and
# erosion v6/v7. Stage D already owns tile clocks, callbacks and checkpoints;
# extend that producer's same line for an incomplete diagnostic prefix.
"""Parent-pinned opt-in production-clock prefix for Stage D v52.

The prefix changes the number of executed steps, never the intended clock or
tile-specific parameter scaling. Option-off code retains the v52 path.
"""

import hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
SOURCE = HERE / "l3_mountain_lem_v52.py"
TARGET = HERE / "l3_mountain_lem_v53.py"
EXPECTED = "2e458d58858b906efc1ee0ff68dbf4288a75983d2f8d3202d7e9a27458801d75"


def once(body, old, new):
    if body.count(old) != 1:
        raise SystemExit("REFUSED v53: unexpected patch point: " + old[:85])
    return body.replace(old, new, 1)


def main():
    raw = SOURCE.read_bytes()
    if hashlib.sha256(raw).hexdigest() != EXPECTED:
        raise SystemExit("REFUSED v53: parent hash changed")
    body = raw.decode("utf-8").replace("\r\n", "\n")
    body = once(body, "#!/usr/bin/env python3\n",
        "#!/usr/bin/env python3\n"
        "# REUSE CHECK: Inspected code inventory, registry, LP handoff, Stage D v52,\n"
        "# erosion v6/v7 and its own checkpoint/callback path. Extend Stage D in\n"
        "# the same line for a diagnostic prefix; no new runner or terrain math.\n")
    body = once(body,
        "def _grow(z_in, geom_, prot_, outl_, K_, D_, U_, acc_, track_, part_path, sig, max_steps, dt, no_stop=False, pit_trace=None):",
        "def _grow(z_in, geom_, prot_, outl_, K_, D_, U_, acc_, track_, part_path, sig, max_steps, dt, no_stop=False, pit_trace=None, prefix_steps=None):")
    body = once(body,
        "    trace_rows = [] if pit_trace is not None else None\n",
        "    trace_rows = [] if pit_trace is not None else None\n"
        "    run_steps = max_steps if prefix_steps is None else int(prefix_steps)\n"
        "    if not 1 <= run_steps <= max_steps:\n"
        "        raise RuntimeError('REFUSED v53: prefix exceeds this tile planned step count')\n")
    body = once(body, "    while done < max_steps:\n        n_ = min(chunk, max_steps - done)\n",
        "    while done < run_steps:\n        n_ = min(chunk, run_steps - done)\n")
    body = once(body, "        if chunk < max_steps and done < max_steps:\n",
        "        if chunk < max_steps and done < run_steps:\n")
    for axis in ("rows_up", "cols_down", "cols_up", "rows_down", "native"):
        body = once(body, f"trace52('{axis}', fiso))", f"trace52('{axis}', fiso), prefix_steps)")
    body = once(body,
        "    max_steps = int(job.get('n_steps', max_steps)); us_ = float(job.get('upl_scale', 1.0))\n",
        "    max_steps = int(job.get('n_steps', max_steps)); us_ = float(job.get('upl_scale', 1.0))\n"
        "    prefix_steps = job.get('prefix_steps')\n"
        "    if prefix_steps is not None and not 1 <= prefix_steps <= max_steps:\n"
        "        raise RuntimeError('REFUSED v53: prefix exceeds tile planned step count')\n")
    body = once(body,
        "                sig=sig, no_stop=no_stop, iso_factor=round(fiso, 3), iso_mode=iso_mode, resampled=",
        "                sig=sig, no_stop=no_stop, **({'diagnostic_prefix_v53': dict(executed=int(L.get('steps_run')), planned=max_steps, incomplete=True)} if prefix_steps is not None else {}), iso_factor=round(fiso, 3), iso_mode=iso_mode, resampled=")
    body = once(body,
        '    ap.add_argument("--max-steps", type=int, default=600)\n',
        '    ap.add_argument("--max-steps", type=int, default=600)\n'
        '    ap.add_argument("--prefix-steps", type=int, default=None, help="v53 diagnostic: execute only the first N steps of each tile while retaining --max-steps clock and per-tile plan; output is incomplete")\n')
    body = once(body,
        "    a = ap.parse_args()\n    pit_points52 = None\n",
        "    a = ap.parse_args()\n"
        "    if a.prefix_steps is not None:\n"
        "        if a.prefix_steps < 1 or a.prefix_steps > a.max_steps:\n"
        "            raise SystemExit('REFUSED v53: prefix must be positive and no longer than --max-steps')\n"
        "        if 0 < a.upland_steps < a.max_steps and a.prefix_steps > a.upland_steps:\n"
        "            raise SystemExit('REFUSED v53: prefix exceeds the shorter upland tile plan')\n"
        "        if a.plan_only:\n"
        "            raise SystemExit('REFUSED v53: prefix cannot be combined with --plan-only')\n"
        "    pit_points52 = None\n")
    body = once(body,
        "    if pit_points52 is not None:\n        if a.window is None",
        "    if a.prefix_steps is not None:\n"
        "        sig += f'|prefix53:{a.prefix_steps}:incomplete'\n"
        "    if pit_points52 is not None:\n        if a.window is None")
    body = once(body,
        "                   pit_trace_points=pit_points52)   # v38 (R123-4): routing per worker\n",
        "                   pit_trace_points=pit_points52, prefix_steps=a.prefix_steps)   # v38 (R123-4): routing per worker\n")
    body = once(body,
        "                  steps=steps_v48,\n",
        "                  steps=steps_v48,\n"
        "                  **({'diagnostic_prefix_v53': dict(incomplete=True, executed_steps=a.prefix_steps, planned_max_steps=a.max_steps, acceptance='not_assessed')} if a.prefix_steps is not None else {}),\n")
    body = once(body,
        "routing_v38=a.routing, **({'erod_bands_v38': eb_rep} if eb_rep is not None else {}), **({'fit_texture_preserve_v38': ftp_rep} if ftp_rep is not None else {}), gates=g, all_green=all(g.values()), tile_ledger=ledger)",
        "routing_v38=a.routing, **({'erod_bands_v38': eb_rep} if eb_rep is not None else {}), **({'fit_texture_preserve_v38': ftp_rep} if ftp_rep is not None else {}), gates=g, all_green=all(g.values()) and a.prefix_steps is None, tile_ledger=ledger)")
    TARGET.write_text(body, encoding="utf-8", newline="\n")
    print(TARGET, hashlib.sha256(TARGET.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
