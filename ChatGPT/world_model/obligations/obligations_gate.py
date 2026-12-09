"""Launcher gate: refuse a job whose declared region breaks an authored obligation.

It sits in front of the existing supervisor. A round's run_job.ps1 calls

  python obligations_gate.py --project <root> --declaration <file> --report <owner report prefix> -- <supervisor command...>

in place of calling the supervisor directly. The gate reads the declaration, runs the registry check for each
declared region, writes <report>.obligations.json, and then either runs the command unchanged or exits 3.
The command runs with CEAROI_OBLIGATIONS_RECORD set to that record, so a worker can prove with declared.py that
the window it works lies inside a declared region.

Declaration (JSON), exactly one of:
  {"no_world_region": true, "kind": "analytical_plane", "reason": "509 by 509 plane, no world cells"}
  {"regions": [{"sheet": "lp", "bbox": [y0, x0, y1, x1]} or {"sheet": "lp", "instance": "LP-E024"}],
   "accept": [{"obligation_id": "OBL-...", "reason": "...", "authority": "author decision D-..."}]}

Rules (version 2, after the 24 November audit):
  - No declaration: refused. A job cannot skip the gate by saying nothing.
  - "no_world_region" needs a kind from NO_WORLD_KINDS and a reason of at least three different words. It is recorded.
    Worker scripts on the command line are scanned for names of world data; a match is recorded as a warning.
  - A region names its sheet. A box has four numbers inside the sheet with y0 < y1 and x0 < x1; it is rounded outward.
    An empty, reversed or off-sheet box is refused. A caller-supplied locator is refused.
  - A region on a sheet without locators (anything but lp in version 1) is refused unless accepted by name
    as "SHEET-NOT-COVERED:<sheet>". That keeps other sheets from passing silently.
  - An acceptance names a current row that a declared region overlaps, gives a reason of at least three different
    words and an authority that names a ruling (R117), a decision (D-57, ADQ-53) or the author with a date.
    An acceptance of an unknown row, or of a row no declared region touches, is refused.
  - A malformed declaration is refused, never a crash that the caller might ignore.
"""
import argparse
import hashlib
import json
import math
import os
import re
import subprocess
import sys
from pathlib import Path
from zipfile import BadZipFile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from registry_lib import HERE, SHAPE, SHEETS, Registry, read_json  # noqa: E402

REFUSED = 3
NO_WORLD_KINDS = {'analytical_plane', 'manufactured_fixture', 'earth_reference_data', 'software_test', 'documentation'}
WORLD_DATA_MARKERS = ('intermediates/rf1', 'rf1/', 'lp_elev', 'lp_partition', 'lp_districts', 'drainage_integrity_', 'CONTROL_50M',
                      'S13_compositions', 'world_stitch')
_ID = re.compile(r'\b(R\d+|D-\d+|ADQ-\d+)\b')


def reason_ok(text):
    words = {w.lower() for w in re.findall(r'[A-Za-z]{2,}', str(text or ''))}
    return len(str(text or '').strip()) >= 12 and len(words) >= 3


def authority_ok(text):
    t = str(text or '')
    return bool(_ID.search(t)) or ('author' in t.lower() and bool(re.search(r'\d', t)))


def normalise_region(spec):
    """Return (region, None) or (None, problem). Rounds a box outward to whole native cells."""
    if not isinstance(spec, dict):
        return None, 'a region is not an object'
    sheet = str(spec.get('sheet') or '').strip().lower()
    if not sheet:
        return None, 'a region names no sheet'
    if sheet not in SHEETS:
        return None, 'unknown sheet "%s"' % sheet
    if 'locator' in spec:
        return None, 'a region may be a box or an instance, not a caller-supplied locator'
    if ('bbox' in spec) == ('instance' in spec):
        return None, 'a region needs exactly one of bbox and instance'
    if 'instance' in spec:
        if not isinstance(spec['instance'], str) or not spec['instance'].strip():
            return None, 'instance must be a name'
        return dict(sheet=sheet, instance=spec['instance'].strip()), None
    b = spec['bbox']
    if not (isinstance(b, (list, tuple)) and len(b) == 4
            and all(isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) for v in b)):
        return None, 'bbox must be four numbers [y0, x0, y1, x1]'
    if b[0] >= b[2] or b[1] >= b[3]:
        return None, 'bbox has empty or reversed extent'
    y0, x0, y1, x1 = math.floor(b[0]), math.floor(b[1]), math.ceil(b[2]), math.ceil(b[3])
    if sheet == 'lp' and not (0 <= y0 < y1 <= SHAPE[0] and 0 <= x0 < x1 <= SHAPE[1]):
        return None, 'bbox %s is empty, reversed or outside the %d by %d sheet' % (list(b), SHAPE[0], SHAPE[1])
    if y0 >= y1 or x0 >= x1 or y0 < 0 or x0 < 0:
        return None, 'bbox %s is empty, reversed or negative' % (list(b),)
    return dict(sheet=sheet, bbox=[y0, x0, y1, x1]), None


def world_data_names(text):
    normalized = text.lower().replace('\\', '/')
    return sorted(marker for marker in WORLD_DATA_MARKERS if marker.lower() in normalized)


def world_data_warnings(command):
    out = []
    for arg in command or []:
        if str(arg).lower().endswith(('.py', '.ps1')) and os.path.isfile(arg):
            try:
                with open(arg, encoding='utf-8', errors='replace') as f:
                    text = f.read()
            except OSError:
                continue
            found = world_data_names(text)
            if found:
                out.append('%s names world data (%s) while the declaration states no world region'
                           % (os.path.basename(arg), ', '.join(found)))
    return out


REPLAY_WORKER = Path(HERE).parent / 'frozen_replay.py'


def replay_worker(path):
    return (path is not None and Path(path).name.lower() == REPLAY_WORKER.name
            and Path(path).resolve() == REPLAY_WORKER.resolve())


def evaluate(project, declaration, registry_path=None, command=None, *, worker=None, job=None, check_only=False,
             ticket=None, round_id=None, report=None):
    """Evaluate geographic obligations and any crop-specific execution release."""
    rec = dict(schema='obligations-gate-v2', declaration=declaration, regions=[], results=[], refusals=[], warnings=[])
    refuse = rec['refusals'].append
    if not isinstance(declaration, dict):
        refuse('no declaration')
        return False, rec
    tile_reader = tile_bundle = None
    from world_model.harness import tile_repair_release as repair
    from world_model.harness import tile_dispatch_release as dispatch
    dispatch_requested = (ticket == dispatch.TICKET or round_id == dispatch.ROUND
                          or worker and Path(worker).resolve().parent == dispatch.D)
    from world_model.harness import order_release
    order_tiles = ticket == order_release.TICKET and 'tile_controls' in declaration
    if (order_tiles or dispatch_requested or ticket == repair.TICKET or round_id == repair.ROUND or 'tile_controls' in declaration
            or worker and Path(worker).resolve().parent == repair.D):
        try:
            release = order_release if order_tiles else dispatch if dispatch_requested else repair
            release.authorize(project, declaration, worker, job, ticket, round_id, report, command, registry_path)
            from world_model import saved_tile_controls as tile_controls
            tile_reader = tile_controls.TileInput(project)
            tile_bundle = tile_controls.read_bundle() if order_tiles or dispatch_requested or job == 'verify_r1' else None
            rec['tile_input_sha256'] = repair.digest(repair.D/'TILE_INPUT.json')
            if tile_bundle is not None:
                rec['saved_bundle_sha256'] = repair.digest(repair.D/'bind_r2/out/BOUND.json')
            rec['tile_windows'] = []
        except (OSError, ValueError, KeyError, IndexError, TypeError, StopIteration, BadZipFile) as exc:
            refuse('Saved tile input refused: %s' % exc)
            return False, rec
    replay = (ticket == 'LP-T001S' or round_id == 't001s04'
              or report and Path(report).resolve().parent == REPLAY_WORKER.parent/'evidence/t001s04'
              or 'replay_control' in declaration or replay_worker(worker) or
              any(replay_worker(arg) for arg in command or ()))
    replay_input = None
    from world_model.harness import dispatch_release, native_release
    native_workers = (native_release.WORKERS['small'], native_release.WORKERS['verify'])
    native_worker = worker and Path(worker).resolve() in native_workers
    native = native_worker or any(Path(arg).name in ('compare.py','readback.py')
                                  and Path(arg).resolve() in native_workers for arg in command or ())
    c_workers = {dispatch_release.DIRECTORY/name for size,name in dispatch_release.STEPS.values() if size}
    c_worker = worker and Path(worker).resolve() in c_workers
    c_geo = (c_worker or any(Path(arg).name in ('dispatch.py','readback.py') and Path(arg).resolve() in c_workers
                             for arg in command or ())
             or ((ticket == dispatch_release.TICKET or round_id == dispatch_release.ROUND)
                 and job != 'tests_r1'))
    replay = replay or native or c_geo
    if replay:
        # Input verification alone cannot release a worker.
        rec['execution_held'] = True
        from world_model import frozen_replay_controls as controls
        match = re.fullmatch(r'(small|large)_r[0-9]+', job or '')
        if native:
            match = re.fullmatch(r'(small|verify)_r[1-3]', job or '')
        valid_worker = (match and native_worker and native_release.WORKERS[match[1]] == Path(worker).resolve()
                        and (ticket, round_id) == (native_release.TICKET, native_release.ROUND)) if native else replay_worker(worker)
        size = 'small' if native else match[1] if match else None
        if c_geo:
            size, filename = dispatch_release.STEPS.get(job, (None, None))
            valid_worker = (size and c_worker and Path(worker).resolve() == dispatch_release.DIRECTORY/filename
                            and (ticket, round_id) == (dispatch_release.TICKET, dispatch_release.ROUND))
        if (not valid_worker or not size or
                registry_path and Path(registry_path).resolve() != Path(HERE, 'REGISTRY.json').resolve()):
            refuse('Frozen replay needs the installed consumer, named crop job and current registry')
            return False, rec
        try:
            replay_input, rec['replay_input'] = controls.read_control(project, size, declaration)
        except (OSError, ValueError, KeyError, IndexError, TypeError, EOFError, BadZipFile) as exc:
            refuse('Frozen replay input refused: %s' % exc)
            return False, rec
    if 'no_world_region' in declaration and type(declaration['no_world_region']) is not bool:
        refuse('no_world_region must be a JSON boolean')
        return False, rec
    if declaration.get('no_world_region'):
        if 'regions' in declaration or declaration.get('accept'):
            refuse('declaration states no_world_region together with regions or acceptances')
        if not isinstance(declaration.get('kind'), str) or declaration['kind'] not in NO_WORLD_KINDS:
            refuse('no_world_region needs a kind, one of: ' + ', '.join(sorted(NO_WORLD_KINDS)))
        if not reason_ok(declaration.get('reason')):
            refuse('no_world_region needs a stated reason of at least three different words')
        rec['warnings'] = world_data_warnings(command)
        return not rec['refusals'], rec
    regions = declaration.get('regions')
    if not isinstance(regions, list) or not regions:
        refuse('declaration names no region (a list) and does not state no_world_region')
        return False, rec
    raw_accept = declaration.get('accept', [])
    if not isinstance(raw_accept, list):
        refuse('accept must be a list')
        raw_accept = []
    norm = []
    for spec in regions:
        r, problem = normalise_region(spec)
        if problem:
            refuse(problem)
        else:
            norm.append(r)
    rec['regions'] = norm
    try:
        reg = tile_reader.registry if tile_reader is not None else Registry(project, registry_path)
    except (OSError, ValueError, KeyError) as e:
        refuse('registry cannot be read: %s' % e)
        return False, rec
    current = {o['obligation_id'] for o in reg.rows if o['status'] == 'CURRENT'}
    uncovered = {'SHEET-NOT-COVERED:%s' % r['sheet'] for r in norm if r['sheet'] != 'lp'}
    accept = {}
    for a in raw_accept:
        if not isinstance(a, dict) or not isinstance(a.get('obligation_id'), str):
            refuse('an acceptance is not an object naming an obligation_id')
            continue
        oid = a['obligation_id']
        if oid not in current and oid not in uncovered:
            refuse('acceptance of %s names no current row and no declared uncovered sheet' % oid)
        elif not reason_ok(a.get('reason')) or not authority_ok(a.get('authority')):
            refuse('acceptance of %s lacks a reason of three different words, or an authority that names a ruling, '
                   'a decision or the author with a date' % oid)
        else:
            accept[oid] = a
    used = set()
    for r in norm:
        if r['sheet'] != 'lp':
            key = 'SHEET-NOT-COVERED:%s' % r['sheet']
            if key in accept:
                used.add(key)
            else:
                refuse('sheet %s has no locators in registry version 1; accept "%s" with a reason to proceed' % (r['sheet'], key))
            rec['results'].append(dict(sheet=r['sheet'], checked=False))
            continue
        try:
            res = reg.check({k: v for k, v in r.items() if k != 'sheet'}, accept)
        except KeyError as e:
            refuse('region cannot be resolved: %s' % e)
            continue
        except (OSError, ValueError) as e:
            refuse('registry data cannot be read, so the region cannot be checked: %s' % e)
            continue
        if not res['cells']:
            refuse('region %s covers no cells' % res['region'])
        if tile_reader is not None:
            try:
                rec['tile_windows'].append(tile_controls.qualify_window(tile_reader, r, res, tile_bundle))
            except (OSError, ValueError, KeyError, IndexError, TypeError, StopIteration, BadZipFile) as exc:
                refuse('Saved tile coverage refused on %s: %s' % (r['bbox'], exc))
                rec['results'].append(res)
                return False, rec
        if replay_input is not None:
            try:
                controls.bind_registry_hit(reg, r, res, replay_input)
            except (KeyError, TypeError, ValueError) as exc:
                refuse('Frozen replay coverage refused: %s' % exc)
        used |= {h['obligation_id'] for h in res['hits'] if h['flag'] == 'ACCEPTED'}
        if res['untested_ids']:
            w = '%d current rows on this sheet have no locator and were not tested: %s' % (len(res['untested_ids']), ', '.join(res['untested_ids']))
            if w not in rec['warnings']:
                rec['warnings'].append(w)
        unresolved = res.get('unresolved_route_corridors', [])
        if unresolved:
            w = 'Physical route corridors with unresolved extent: ' + ', '.join(unresolved)
            if w not in rec['warnings']:
                rec['warnings'].append(w)
        res['hits'] = [dict(flag=h['flag'], obligation_id=h['obligation_id'], carrier=h['carrier'], share_of_region=h['share_of_region'])
                       for h in res['hits']]
        rec['results'].append(res)
        for b in res['blocking']:
            refuse('region %s overlaps %s, which the control surface does not carry' % (res['region'], b))
    for oid in sorted(set(accept) - used):
        refuse('acceptance of %s is not needed: no declared region overlaps it' % oid)
    if replay_input is not None:
        rec['input_check_passed'] = not rec['refusals']
        if command or not check_only:
            if not ticket or check_only:
                refuse(controls.EXECUTION_HOLD)
            elif not rec['refusals']:
                from world_model.harness.replay_release import authorize
                if native:
                    authorize = native_release.authorize
                elif c_geo:
                    authorize = dispatch_release.authorize
                try:
                    rec['release'] = authorize(project, job, ticket, round_id, report, command, rec['replay_input'])
                    rec['execution_held'] = False
                except (OSError, ValueError, KeyError, StopIteration) as exc:
                    refuse('Frozen replay execution refused: %s' % exc)
    return not rec['refusals'], rec


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--project', required=True)
    ap.add_argument('--declaration')
    ap.add_argument('--report', required=True)
    ap.add_argument('--registry')
    ap.add_argument('--worker')
    ap.add_argument('--job')
    ap.add_argument('--ticket')
    ap.add_argument('--round', dest='round_id')
    ap.add_argument('--check-only', action='store_true')
    ap.add_argument('command', nargs=argparse.REMAINDER)
    a = ap.parse_args()
    cmd = a.command[1:] if a.command[:1] == ['--'] else a.command
    # Importing the signed reader initializes Numba cache directories. Keep the
    # owner work tree fresh until the Windows supervisor has admitted the job.
    replay_cache = None
    from world_model.harness import dispatch_release, native_release
    b_geo = ((a.ticket, a.round_id) == (native_release.TICKET, native_release.ROUND) and a.worker
             and Path(a.worker).resolve() in (native_release.WORKERS['small'],native_release.WORKERS['verify']))
    c_geo = ((a.ticket, a.round_id) == (dispatch_release.TICKET, dispatch_release.ROUND)
             and dispatch_release.STEPS.get(a.job, (None,))[0] is not None)
    if c_geo or b_geo or ((a.ticket, a.round_id) == ('LP-T001S', 't001s04') and replay_worker(a.worker)):
        directory = dispatch_release.DIRECTORY if c_geo else native_release.DIRECTORY if b_geo else REPLAY_WORKER.parent/'evidence/t001s04'
        os.environ['NUMBA_CACHE_DIR'] = str(directory/'gate_cache')
        if b_geo or c_geo or a.job in ('small_r1', 'large_r1'):
            replay_cache = os.path.abspath(directory/a.job/'w/n')
            if os.name == 'nt':
                replay_cache = '\\\\?\\' + replay_cache
    decl = None
    if a.declaration and os.path.exists(a.declaration):
        try:
            decl = read_json(a.declaration, 'utf-8-sig')
        except ValueError:
            decl = None
    ok, rec = evaluate(a.project, decl, a.registry, cmd, worker=a.worker, job=a.job, check_only=a.check_only,
                       ticket=a.ticket, round_id=a.round_id, report=a.report)
    rec['allowed'] = ok and not a.check_only and not rec.get('execution_held', False)
    with open(a.registry or os.path.join(HERE, 'REGISTRY.json'), 'rb') as f:
        rec['registry_sha256'] = hashlib.sha256(f.read()).hexdigest()
    record = os.path.abspath(a.report + '.obligations.json')
    with open(record, 'x' if a.ticket else 'w', encoding='utf-8') as f:
        json.dump(rec, f, indent=1)
    for w in rec['warnings']:
        sys.stderr.write('OBLIGATIONS GATE WARNING: ' + w + '\n')
    if not ok:
        sys.stderr.write('OBLIGATIONS GATE REFUSED:\n  ' + '\n  '.join(rec['refusals']) + '\n')
        sys.exit(REFUSED)
    if not cmd or a.check_only:
        return
    environment = dict(os.environ, CEAROI_OBLIGATIONS_RECORD=record)
    if replay_cache and rec.get('release'):
        environment['NUMBA_CACHE_DIR'] = replay_cache
    sys.exit(subprocess.call(cmd, env=environment))


if __name__ == '__main__':
    main()
