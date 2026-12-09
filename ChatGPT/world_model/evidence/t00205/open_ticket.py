"""Verify the saved inputs, roll the completed cycle forward and open T002 under lock."""
import json
import shutil
import subprocess

from world_model.harness import harness_dashboard as dashboard, tile_release as scope
from world_model.harness.path_gate import validate
from world_model.harness.queue import run, transition
from world_model.harness.replay_release import MODEL, PRIMARY, REPO, digest, read, require
from world_model.harness.ticket_budget import QUEUE, locked_queue
from world_model.obligations.registry_lib import Registry
from world_model.safe_io import write_new_json

D = scope.DIRECTORY


def committed(path, rev):
    rel = path.relative_to(REPO).as_posix()
    return json.loads(subprocess.check_output(['git','show',rev+':'+rel], cwd=REPO))


def prepare():
    spec = read(scope.RELEASE)
    rev = spec['prerequisite_commit']
    require(subprocess.check_output(['git','rev-parse','HEAD'],cwd=REPO,text=True).strip() == rev, 'Wrong checkout')
    ck = scope.PRIOR/'checkpoint/CHECKPOINT.json'
    cp = read(ck)
    require(digest(ck) == spec['checkpoint_sha256'] and cp == committed(ck,rev), 'Wrong C checkpoint')
    for path, expected in cp['records'].items():
        require(digest(REPO/path) == expected, 'Changed C close record: '+path)
    q = read(QUEUE)
    require(q == committed(QUEUE,rev) and cp['cycle_usage'] == dashboard.owner_usage(q)
            and all(t['status'] != 'in_progress' for t in q['tickets']), 'Unexpected opening queue')
    require(digest(scope.REPORT) == spec['report_sha256'], 'Registered tt27 report differs')
    ledger = read(MODEL/'obligations/records/out/LEDGER.json')
    assets = {k:ledger['inputs'][k] for k in ('districts_json','districts_npz')}
    for asset in assets.values():
        require(digest(PRIMARY/asset['path']) == asset['sha256'], 'District source differs')
    catalog, blocks = Registry(str(PRIMARY)).districts()
    bp = catalog['block_px']
    old = scope.REPORT.parent
    table = old/'build_r1/out/TILES.json'
    independent = old/'check_r1/out/CHECK.json'
    raw = [table, independent, scope.REPORT, ck]
    cases = []
    for row, check in zip(read(table), read(independent), strict=True):
        label = row['folder']
        path = table.parent/label/'journal/commit-000001.json'
        journal = read(path)
        require(journal == committed(path,rev), 'Changed journal index: '+label)
        state = journal['state']
        blob = path.parent/journal['blob']['path']
        require(digest(blob) == journal['blob']['sha256'] and blob.stat().st_size == journal['blob']['bytes'],
                'Changed saved payload: '+label)
        box = state['system_bbox']
        require(box == state['native_bbox'] and state['request']['tile_plan']['span_km'] == row['span_km']
                and state['request']['basin'] == row['basin'] == check['basin']
                and state['finite_cells'] == row['native_cells'] == check['owned']
                and len(state['trunk_tiles']) == row['tiles'] == check['tiles']
                and state['shore_yx'] == check['marine_terminal_native_yx']
                and check['span_km'] == row['span_km'], 'Historical evidence disagrees: '+label)
        names = set()
        for tile in state['trunk_tiles']:
            y,x,Y,X = tile['local_read_bbox']
            overlap = blocks[(box[0]+y)//bp:(box[0]+Y-1)//bp+1, (box[1]+x)//bp:(box[1]+X-1)//bp+1]
            names.update(catalog['instances'][int(i)-1]['district_instance_id'] for i in set(overlap.ravel()) if i>0)
        cases.append(dict(folder=label, bbox=box, source_yx=state['source_yx'], shore_yx=state['shore_yx'],
            span_km=row['span_km'], tiles=row['tiles'], saved_finite=row['native_cells'],
            saved_seams=check['cross_tile_exits'], district_blocks_in_tile_read_boxes=sorted(names),
            commit_sha256=digest(path), blob_sha256=digest(blob)))
        raw += [path,blob]
    require({c['folder'] for c in cases} == {'p12_30','p12_80','p14_30','p14_80'}, 'Unexpected index coverage')
    require({tuple(r['bbox']) for r in read(D/'OBLIGATIONS.json')['regions']} == {tuple(c['bbox']) for c in cases},
            'Wrong geographic scope')
    names = sorted({n for c in cases for n in c['district_blocks_in_tile_read_boxes']})
    require(names and all((D/(n+'.txt')).is_file() for n in names), 'Missing geographic lookup')
    write_new_json(D/'INDEX.json',dict(cases=cases,district_inputs=assets,
        coverage='District block intersections with saved tile read rectangles. Finite-cell membership requires the geographic owner.'))
    write_new_json(D/'DEPENDENCY.json',dict(commit=rev,checkpoint_sha256=digest(ck),checked_records=len(cp['records']),
        crops=cp['crops'],cycle_usage=cp['cycle_usage'],ticket='LP-T001C',status='pass'))
    inputs = raw + [MODEL/f for f in ('harness/tile_release.py','harness/ticket_budget.py','harness/replay_release.py',
        'obligations/obligations_gate.py','obligations/REGISTRY.json','trunk_tiles.py','obligations/records/out/LEDGER.json')]
    inputs += [D/name for name in ('open_ticket.py','RELEASE.json','COMMAND.txt','OBLIGATIONS.json','software.json',
        'run_job.ps1','admission_checks.py','index.py','INDEX.json','DEPENDENCY.json')]
    write_new_json(D/'INPUTS.json',dict(files={p.relative_to(REPO).as_posix():digest(p) for p in inputs}))
    require(shutil.disk_usage(D).free > 68719476736+12*3500000,'Insufficient disk headroom')
    with locked_queue(QUEUE) as live:
        require(live == q, 'Queue changed during preparation')
        usage = dashboard.owner_usage(live)
        require(usage == cp['cycle_usage'] and usage['jobs'] == 14 and round(usage['owner_seconds'],6)==499.897136
                and not usage['pending_seconds'] and all(t['status'] in dashboard.CLOSED for t in live['tickets']
                if t['id'] in live['cycle']['authorized_tickets']), 'Previous cycle differs')
        live['previous_cycles'].append(dict(live['cycle'],status='closed',final_usage=usage,
            checkpoint='ChatGPT/world_model/evidence/t001c04/checkpoint/CHECKPOINT.json'))
        live['cycle'] = dict(id=scope.TICKET,status='active',ceiling=dict(jobs=12,owner_seconds=1800),
            authorized_tickets=[scope.TICKET],gate_exceptions=0,basis=scope.RELEASE_SHA256)
        ticket = next(t for t in live['tickets'] if t['id']==scope.TICKET)
        require(ticket['used'] == dict(jobs=0,owner_seconds=0,fix_attempts=0) and
            all(ticket['budget'][k] == v for k,v in live['cycle']['ceiling'].items()), 'T002 budget differs')
        ticket.update(ledger_rows=names,needs_author=True,author_release=scope.RELEASE_SHA256,
                      input_manifest_sha256=digest(D/'INPUTS.json'))
        transition(live,scope.TICKET,'in_progress')
        validate(live)
    run('render',QUEUE)
    print('T002 open. Verified',len(cp['records']),'C records.')
    for case in cases:
        print(case['folder'],case['tiles'],case['district_blocks_in_tile_read_boxes'])


if __name__ == '__main__':
    prepare()