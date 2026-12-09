"""Freeze the companion descriptor and open the one-ticket repair cycle under lock."""
import shutil
from pathlib import Path

from world_model.harness import harness_dashboard as dash
from world_model.harness.queue import run, transition
from world_model.harness.replay_release import MODEL, PRIMARY, REPO, digest, read, require
from world_model.harness.ticket_budget import QUEUE, locked_queue
from world_model.harness.tile_repair_release import D, PRIOR, RELEASE, TICKET
from world_model.lp_basin_routes import resolve_basin_routes
from world_model.safe_io import write_new_json

RF = 'v3_new_world/modeling/intermediates/rf1/'


def descriptor():
    index = read(PRIOR/'INDEX.json')
    cases = index['cases']
    first = cases[0]
    saved = MODEL/'evidence/tt27/build_r1/out'
    sources = {}
    receipts = {}
    def register(key, checkout, path, sha):
        base = PRIMARY if checkout == 'primary' else REPO
        require(digest(base/path) == sha, 'Changed '+path)
        sources[key] = dict(path=path,sha256=sha,checkout=checkout)

    for case in cases:
        journal = saved/case['folder']/'journal/commit-000001.json'
        state = read(journal)['state']
        blob = journal.parent/read(journal)['blob']['path']
        require(digest(journal) == case['commit_sha256'] and digest(blob) == case['blob_sha256'],
                'Frozen journal differs: '+case['folder'])
        receipts[case['folder']] = dict(commit=journal.relative_to(REPO).as_posix(), sha256=digest(journal),
            blob=blob.relative_to(REPO).as_posix(),blob_sha256=digest(blob),original_sources=state['sources'])
        for key,old,checkout in [('labels','basin_labels','primary'),('partition','partition','primary'),
                                 ('regions','rough_regions','primary'),('patch','ruled_terrain_patches','worktree')]:
            item = state['sources'][old]
            if key in sources:
                require((item['path'],item['sha256']) == (sources[key]['path'],sources[key]['sha256']), 'Span source differs')
            else:
                register(key,checkout,item['path'],item['sha256'])

    register('registry','worktree','ChatGPT/world_model/obligations/REGISTRY.json',
             read(PRIOR/'index_r1_precheck.obligations.json')['registry_sha256'])
    register('routing','primary',RF+'basin_routing_20261004_v1/basin_routing_final.json',
             '288b1928e82e15414092a2aef282f14fe431e1aa1082e559c8f33b593bc3800e')
    register('bindings','primary',RF+'rough_region_bindings_20260926_v2/rough_region_bindings_all_v2.json',
             '2d668ff53fef0ccab553a349e5886226b662684d3985785e90756b587ec90b25')
    register('region_table','primary',RF+'uplift_field_20260927_v2_lp/lp_uplift_table.json',
             '35c7dea4bb37cd269c9fca2a6dc259524092475aa6477374d4b1c3d8bd1f3854')
    rows = read(REPO/sources['registry']['path'])['obligations']
    routes = {k:v for k,v in resolve_basin_routes(rows).items() if k.startswith('P')}
    ledger = read(PRIMARY/sources['routing']['path'])['continents']['lp|2|Palantine']['basins']
    require(routes.keys() == ledger.keys(), 'Palantine roster differs')
    for basin,node in routes.items():
        row = ledger[basin]
        require(row['index'] == basin and int(row['basin_id']) == node['native_label']
                and row['status'] == node['status'], 'Ledger origin or disposition differs '+basin)
        node['ledger_sink_yx'] = [row['sink_y'],row['sink_x']]
        if node['legs']:
            leg, = node['legs']
            term = row['terminal']
            require((leg['direction'],leg['receiver_kind'],leg['ledger_point_yx'],leg['bind_method']) ==
                    (term['compass'],term['kind'],[term['point']['native_y'],term['point']['native_x']],term['bind_method']),
                    'Ledger terminal differs '+basin)
    for basin in ('P12','P14'):
        asset = routes[basin]['checked_native_candidate']
        register('candidates','worktree',asset['path'],asset['sha256'])
    table = read(PRIMARY/sources['region_table']['path'])['uplands_v9']['regions_v16']['regions']
    region, = [r for r in table if r['region']=='LP-2']
    binding = read(PRIMARY/sources['bindings']['path'])['regions']['LP-2']
    require(region['kind'] == binding['kind'] == 'raised ridge and hill' and region['provinces'] == binding['provinces']
            == ['LP-RC21','LP-RC15','LP-RC07','LP-RC04','LP-RC39','LP-RC79'] and region['index']==6,
            'Named LP-2 binding differs')
    patch_doc = read(REPO/sources['patch']['path'])
    patch, = [p for p in patch_doc['blocks'] if (p['block_y'],p['block_x'])==(35,65)]
    require(patch['obligation']=='OBL-D111-PATCH-35-65' and patch_doc['codes'][str(patch['form_code'])]=='hill country',
            'Reviewed patch disposition differs')
    signed = read(PRIOR/'READBACK.json')['windows']
    rulings = {s['id'] for w in signed.values() for s in w['ruling_sources']}
    for row in rows:
        if row['obligation_id'] in rulings:
            path = row['source_file']
            register(path,'worktree',path,digest(REPO/path))
    for name in ('OBLIGATIONS.json','build_r1_owner.obligations.json','check_r1_owner.obligations.json',
                 'check_r1/out/CHECK.json','build_r1/out/TILES.json'):
        path = MODEL/'evidence/tt27'/name
        register('historical_'+name,'worktree',path.relative_to(REPO).as_posix(),digest(path))
    return dict(schema='lp-saved-tile-controls-v1', windows=[w['native_bbox'] for w in signed.values()],
        sources=sources, journals=receipts, cases=cases, palantine=routes,
        rough_country=dict(name='LP-2',index=region['index'],kind=binding['kind'],provinces=binding['provinces'],
            province_labels=region['labels'],description=binding['description'],location=next(r['decision'] for r in rows
            if r['obligation_id']=='OBL-R100-2-LP-2')),kind_indices=next(r['locator']['values'] for r in rows
            if r['obligation_id']=='OBL-R103-3'),
        hill_patch=dict(block=[35,65],form='hill country', form_code=patch['form_code'],native_cells=patch['cells'],
                        instance=patch['instance'],review_crop_sha256=patch['source_crop_sha256']),
        consuming_reader='world_model.saved_tile_controls.read_bound_tiles')


def main():
    require(digest(D/'RELEASE.json') == RELEASE,'Changed release')
    spec = read(D/'RELEASE.json')
    cp = read(PRIOR/'checkpoint/CHECKPOINT.json')
    require(digest(PRIOR/'checkpoint/CHECKPOINT.json') == spec['checkpoint_sha256']
            and all(digest(REPO/k) == v for k,v in cp['records'].items()), 'T002 close or opening queue differs')
    before = read(QUEUE)
    require(all(t['status']!='in_progress' for t in before['tickets']) and before['cycle']['status']=='closed'
            and before['cycle']['final_usage']==dash.owner_usage(before)==cp['cycle_usage']
            and not cp['cycle_usage']['pending_seconds'], 'Unsettled opening state')
    for asset in spec['frozen_inputs']:
        require(digest(REPO/asset['path'])==asset['sha256'], 'Frozen ticket input differs')
    require(shutil.disk_usage(D).free > 68719476736+14000000,'Insufficient free disk')
    write_new_json(D/'TILE_INPUT.json',descriptor())
    with (D/'OPEN_QUEUE.json').open('xb') as out:
        out.write(QUEUE.read_bytes())
    paths = [D/name for name in ('TILE_INPUT.json','RELEASE.json','OBLIGATIONS.json','run_job.ps1','COMMAND.txt',
                                 'bind.py','verify.py','open_ticket.py')]
    paths += [MODEL/k for k in ('saved_tile_controls.py','trunk_tiles.py','lp_basin_routes.py','lp_ruled_terrain.py',
             'harness/tile_repair_release.py','harness/replay_release.py','harness/ticket_budget.py',
             'obligations/registry_lib.py','obligations/obligations_gate.py')]
    write_new_json(D/'INPUTS.json',dict(files={p.relative_to(REPO).as_posix():digest(p) for p in paths}))
    with locked_queue(QUEUE) as queue:
        require(queue==before,'Concurrent queue update')
        ticket = next(t for t in queue['tickets'] if t['id']==TICKET)
        require(ticket['budget']==spec['budget'] and not any(ticket['used'].values()) and ticket['agents']==[],
                'Repair is not fresh')
        queue['previous_cycles'].append(dict(queue['cycle'],checkpoint=(PRIOR/'checkpoint/CHECKPOINT.json').relative_to(REPO).as_posix()))
        queue['cycle'] = dict(id=TICKET,status='active',ceiling=dict(jobs=4,owner_seconds=600),
                              authorized_tickets=[TICKET],gate_exceptions=0,basis=RELEASE)
        ticket.update(author_release=RELEASE,input_manifest_sha256=digest(D/'INPUTS.json'))
        transition(queue,TICKET,'in_progress')
        ticket['used']['fix_attempts'] += 1
    run('render',QUEUE)
    print('Opened T002R. Original T002 checkpoint and all',len(cp['records']),'entries verified.')

if __name__ == '__main__':
    main()
