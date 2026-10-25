# REUSE CHECK: Searched code inventory, registry, LP handoff, Stage D v51 and
# erosion v6/v7. Extend Stage D's checkpoint and existing engine pit counts;
# no new runner, engine, terrain equation, or parallel producer line.
"""Extend Stage D v51 with an opt-in, report-only step/pit trace.

REUSE CHECK: searched the code inventory, generation registry, latest LP
handoff, Stage D v51 and erosion v6/v7. Stage D owns tile checkpoints and
erosion v6 already counts new pits. Extend that line; no new runner or engine.
"""

import hashlib
import os
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
SOURCE = HERE / "l3_mountain_lem_v51.py"
TARGET = HERE / "l3_mountain_lem_v52.py"
EXPECTED = "fe8ad5a951e1c6fb81619af03caadf840b2b6ef8ac326deeb1c6252853580c18"


def once(body, old, new):
    if body.count(old) != 1:
        raise SystemExit("REFUSED v52: unexpected patch point: " + old[:70])
    return body.replace(old, new, 1)


def main():
    raw = SOURCE.read_bytes()
    if hashlib.sha256(raw).hexdigest() != EXPECTED:
        raise SystemExit("REFUSED v52: parent hash changed")
    body = raw.decode("utf-8").replace("\r\n", "\n")
    body = once(body, "#!/usr/bin/env python3\n",
        "#!/usr/bin/env python3\n"
        "# REUSE CHECK: Searched code inventory, registry, LP handoff, Stage D v51,\n"
        "# erosion v6/v7. Extend Stage D's checkpoint and v6's existing pit count;\n"
        "# no new runner, engine, terrain equation, or parallel producer line.\n")
    helper = '''def _pit52_native_sample(zz, points, native_hw, axis, factor):
    """Report-only sample through the tile's existing model-to-native resample.

    Heights are working float32, as in the saved raw Stage D array. The filter
    is evaluated only when this opt-in trace is active.
    """
    Ht, Wt = native_hw
    if axis == 'rows_up':
        Hc = zz.shape[0]; fy = Hc / Ht
        b = ndimage.gaussian_filter1d(zz.astype(np.float64), 0.5 * fy, axis=0, mode='nearest')
        def at(y, x):
            q = (y + 0.5) * fy - 0.5
            q0 = int(np.clip(np.floor(q), 0, Hc - 1)); q1 = min(q0 + 1, Hc - 1)
            v = float(np.clip(q - q0, 0, 1))
            return float(np.float32(b[q0, x] * (1 - v) + b[q1, x] * v))
    elif axis == 'cols_up':
        Wc = zz.shape[1]; fx = Wc / Wt
        b = ndimage.gaussian_filter1d(zz.astype(np.float64), 0.5 * fx, axis=1, mode='nearest')
        def at(y, x):
            q = (x + 0.5) * fx - 0.5
            q0 = int(np.clip(np.floor(q), 0, Wc - 1)); q1 = min(q0 + 1, Wc - 1)
            v = float(np.clip(q - q0, 0, 1))
            return float(np.float32(b[y, q0] * (1 - v) + b[y, q1] * v))
    elif axis == 'cols_down':
        Wc = zz.shape[1]; fx = Wc / Wt
        b = zz.astype(np.float64)
        def at(y, x):
            q = (x + 0.5) * fx - 0.5
            q0 = int(np.clip(np.floor(q), 0, Wc - 1)); q1 = min(q0 + 1, Wc - 1)
            v = float(np.clip(q - q0, 0, 1))
            return float(np.float32(b[y, q0] * (1 - v) + b[y, q1] * v))
    elif axis == 'rows_down':
        Hc = zz.shape[0]; fy = Hc / Ht
        b = zz.astype(np.float64)
        def at(y, x):
            q = (y + 0.5) * fy - 0.5
            q0 = int(np.clip(np.floor(q), 0, Hc - 1)); q1 = min(q0 + 1, Hc - 1)
            v = float(np.clip(q - q0, 0, 1))
            return float(np.float32(b[q0, x] * (1 - v) + b[q1, x] * v))
    else:
        def at(y, x):
            return float(np.float32(zz[y, x]))
    return {p['id']: at(p['local_y'], p['local_x']) for p in points}


'''
    body = once(body, "def _grow(z_in, geom_", helper + "def _grow(z_in, geom_")
    body = once(body,
        "def _grow(z_in, geom_, prot_, outl_, K_, D_, U_, acc_, track_, part_path, sig, max_steps, dt, no_stop=False):",
        "def _grow(z_in, geom_, prot_, outl_, K_, D_, U_, acc_, track_, part_path, sig, max_steps, dt, no_stop=False, pit_trace=None):")
    body = once(body,
        "    hist_ = []; done = 0; zc = z_in; stopped = None; rep_ = None\n",
        "    hist_ = []; done = 0; zc = z_in; stopped = None; rep_ = None\n"
        "    trace_rows = [] if pit_trace is not None else None\n")
    body = once(body,
        "                    zc = pp['z']; done = int(pp['done']); hist_ = [float(v_) for v_ in pp['hist']]\n",
        "                    zc = pp['z']; done = int(pp['done']); hist_ = [float(v_) for v_ in pp['hist']]\n"
        "                    if pit_trace is not None:\n"
        "                        if 'pit52' not in pp:\n"
        "                            raise RuntimeError('REFUSED v52: partial lacks requested pit trace')\n"
        "                        trace_rows = json.loads(str(pp['pit52']))\n")
    body = once(body,
        "        except Exception:\n            zc = z_in; done = 0; hist_ = []\n",
        "        except RuntimeError:\n            raise\n"
        "        except Exception:\n            zc = z_in; done = 0; hist_ = []\n"
        "            if pit_trace is not None:\n"
        "                trace_rows = []\n")
    body = once(body,
        "        def stop_(s, zz_, rec_, base=done):\n            hist_.append(rec_.get('crest_p99_m', 0.0))\n",
        "        def stop_(s, zz_, rec_, base=done):\n"
        "            if pit_trace is not None:\n"
        "                trace_rows.append(dict(step=base + s, heights_m=_pit52_native_sample(\n"
        "                    zz_, pit_trace['points'], pit_trace['native_hw'], pit_trace['axis'], pit_trace['factor'])))\n"
        "            if no_stop:\n"
        "                return False\n"
        "            hist_.append(rec_.get('crest_p99_m', 0.0))\n")
    body = once(body,
        "stop=None if no_stop else stop_, track_mask=track_, routing=_ROUTING38)",
        "stop=(stop_ if pit_trace is not None else (None if no_stop else stop_)), track_mask=track_, routing=_ROUTING38)")
    body = once(body,
        "        done += int(rep_.get('lem', {}).get('steps_run') or n_)\n",
        "        if pit_trace is not None:\n"
        "            rows = rep_.get('steps', [])\n"
        "            if len(rows) != len(trace_rows) - done:\n"
        "                raise RuntimeError('REFUSED v52: missing per-step trace callback or pit counts')\n"
        "            for tr, er in zip(trace_rows[done:], rows):\n"
        "                tr['new_interior_pits'] = int(er['new_interior_pits'])\n"
        "        done += int(rep_.get('lem', {}).get('steps_run') or n_)\n")
    body = once(body,
        "            _savez_atomic(part_path, z=zc, done=done, hist=np.array(hist_), sig=sig)\n",
        "            if pit_trace is None:\n"
        "                _savez_atomic(part_path, z=zc, done=done, hist=np.array(hist_), sig=sig)\n"
        "            else:\n"
        "                _savez_atomic(part_path, z=zc, done=done, hist=np.array(hist_), sig=sig, pit52=json.dumps(trace_rows))\n")
    body = once(body,
        "    rep_.setdefault('seconds_warm_step', None)\n",
        "    rep_.setdefault('seconds_warm_step', None)\n"
        "    if pit_trace is not None:\n"
        "        if len(trace_rows) != done or [r['step'] for r in trace_rows] != list(range(1, done + 1)):\n"
        "            raise RuntimeError('REFUSED v52: incomplete or out-of-order pit trace')\n"
        "        rep_['pit_trace_v52'] = trace_rows\n")
    body = once(body,
        "    Ht, Wt = own.shape\n    inv33 = job.get('iso33');",
        "    Ht, Wt = own.shape\n"
        "    pit_points = [dict(id=p['id'], global_y=p['y'], global_x=p['x'],\n"
        "                       local_y=p['y'] - y0 - y0w, local_x=p['x'] - x0 - x0w)\n"
        "                  for p in job.get('pit_trace_points', [])\n"
        "                  if y0 + y0w <= p['y'] < y1 + y0w and x0 + x0w <= p['x'] < x1 + x0w]\n"
        "    trace_on = job.get('pit_trace_points') is not None\n"
        "    def trace52(axis, factor):\n"
        "        return dict(points=pit_points, native_hw=(Ht, Wt), axis=axis, factor=factor) if trace_on else None\n"
        "    inv33 = job.get('iso33');")
    # Route the optional sampler through all five existing resample branches.
    needle = "part, sig, max_steps, dt, no_stop)"
    if body.count(needle) != 5:
        raise SystemExit("REFUSED v52: expected five Stage D growth branches")
    axes = ["rows_up", "cols_down", "cols_up", "rows_down", "native"]
    pieces = body.split(needle)
    body = pieces[0]
    for axis, tail in zip(axes, pieces[1:]):
        body += "part, sig, max_steps, dt, no_stop, trace52('%s', fiso))" % axis + tail
    body = once(body,
        "    L = rep.get('lem', {})\n    meta = dict(tile=ti,",
        "    L = rep.get('lem', {})\n"
        "    pit_meta = dict(points=pit_points, rows=rep['pit_trace_v52'],\n"
        "                    final_new_interior_pits=rep.get('bed_connectivity', {}).get('new_interior_pits_final')) if trace_on else None\n"
        "    meta = dict(tile=ti,")
    body = once(body,
        "                seconds=round(time.perf_counter() - ts, 1), warm_step=rep['seconds_warm_step'], pid=os.getpid(),",
        "                seconds=round(time.perf_counter() - ts, 1), warm_step=rep['seconds_warm_step'], pid=os.getpid(),\n"
        "                **({'pit_trace_v52': pit_meta} if pit_meta is not None else {}),")
    body = once(body,
        "    ap.add_argument(\"--workers\", type=int, default=6,",
        "    ap.add_argument('--pit-trace-point', action='append', default=None, metavar='ID:Y:X',\n"
        "                    help='v52 diagnostic only: repeated unique ID and global integer row/column; report engine pits and native-working heights each step')\n"
        "    ap.add_argument(\"--workers\", type=int, default=6,")
    body = once(body,
        "    a = ap.parse_args()\n",
        "    a = ap.parse_args()\n"
        "    pit_points52 = None\n"
        "    if a.pit_trace_point is not None:\n"
        "        pit_points52 = []\n"
        "        for item in a.pit_trace_point:\n"
        "            try:\n"
        "                ident, yy, xx = item.split(':')\n"
        "                if not ident or any(p['id'] == ident for p in pit_points52):\n"
        "                    raise ValueError('empty or duplicate ID')\n"
        "                pit_points52.append(dict(id=ident, y=int(yy), x=int(xx)))\n"
        "            except ValueError as exc:\n"
        "                raise SystemExit('REFUSED v52: --pit-trace-point requires unique ID:Y:X') from exc\n")
    body = once(body,
        "    ledger = []\n    sig = f\"{(Path(a.sig_field_as)",
        "    ledger = []\n    sig = f\"{(Path(a.sig_field_as)")
    body = once(body,
        "    if a.upland_u_headroom:\n        sig = sig + f'|uh21:",
        "    if pit_points52 is not None:\n"
        "        if a.window is None or any(not (y0w <= p['y'] < y0w + H and x0w <= p['x'] < x0w + W) for p in pit_points52):\n"
        "            raise SystemExit('REFUSED v52: trace points must lie in the explicit window')\n"
        "        sig += '|pit52:' + json.dumps(pit_points52, sort_keys=True)\n"
        "    if a.upland_u_headroom:\n        sig = sig + f'|uh21:")
    body = once(body,
        "                   acc_scale=a.acc_scale, dt=a.dt, max_steps=a.max_steps, iso_mode=a.iso_mode, sig=sig, routing=a.routing, work=str(work))",
        "                   acc_scale=a.acc_scale, dt=a.dt, max_steps=a.max_steps, iso_mode=a.iso_mode, sig=sig, routing=a.routing, work=str(work),\n"
        "                   pit_trace_points=pit_points52)")
    body = once(body,
        "    if no_growth_v48 is not None:\n        report['no_growth_v49']",
        "    if pit_points52 is not None:\n"
        "        report['pit_trace_v52'] = dict(points=pit_points52, tiles=[\n"
        "            dict(tile=t['tile'], bbox=t['bbox'], **t['pit_trace_v52']) for t in ledger])\n"
        "    if no_growth_v48 is not None:\n        report['no_growth_v49']")
    if TARGET.exists():
        if TARGET.read_text(encoding="utf-8") != body:
            raise SystemExit("REFUSED v52: target exists with different content")
        return
    tmp = TARGET.with_name(TARGET.name + ".tmp")
    with tmp.open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(body)
        stream.flush()
        os.fsync(stream.fileno())
    if tmp.read_text(encoding="utf-8") != body:
        raise SystemExit("REFUSED v52: temporary readback failed")
    os.replace(tmp, TARGET)


if __name__ == "__main__":
    main()
