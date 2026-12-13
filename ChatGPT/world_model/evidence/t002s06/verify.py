"""Independently trace the frozen native grids and examine every published dispatch shard."""
import argparse
import hashlib
import unittest
from collections import Counter
from pathlib import Path

import numpy as np
from scipy.ndimage import maximum_filter
from cearoi_native_geom_v1 import NativeTransform
from world_model.checkpoint import CheckpointStore
from world_model.evidence.tf27.check_feeders import downhill, terminals
from world_model.harness.replay_release import MODEL, digest, read, require
from world_model.harness.tile_dispatch_release import BUNDLE, D
from world_model.harness.tile_repair_release import PRIOR
from world_model.obligations import declared
from world_model.safe_io import write_new_json
from world_model.saved_tile_dispatch import CellMismatch
from world_model.harness import tile_dispatch_release as release
from world_model.harness.ticket_budget import QUEUE


def compare(case, field, actual, expected, points):
    a,b = np.asarray(actual),np.asarray(expected)
    require(a.shape == b.shape, f'{case} {field} shape {a.shape} vs {b.shape}')
    if a.dtype.kind == 'f' or b.dtype.kind == 'f':
        require(a.dtype == b.dtype, field+' height representation changed')
        bad = a.view('u'+str(a.itemsize)) != b.view('u'+str(b.itemsize))
    else:
        bad = a != b
    if bad.any():
        i = np.argwhere(bad)[0][0]
        raise CellMismatch(case, field, points[i], f'observed {a[i]}, expected {b[i]}')


def same_points(case, field, actual, expected):
    actual = list(map(tuple,actual))
    expected = set(map(tuple,expected))
    seen = set()
    for point in actual:
        if point in seen or point not in expected:
            raise CellMismatch(case,field,point,'extra or duplicate native coordinate')
        seen.add(point)
    if seen != expected:
        raise CellMismatch(case,field,min(expected-seen),'missing native coordinate')


def audit(root,case,catalog,blocks,classes,reports):
    name,box = case['folder'],case['bbox']
    a,b,c,d = box
    commit = MODEL/'evidence/tt27/build_r1/out'/name/'journal/commit-000001.json'
    doc = read(commit)
    blob = commit.parent/doc['blob']['path']
    require(digest(commit) == case['commit_sha256'] and digest(blob) == case['blob_sha256'], 'Source identity differs')
    with np.load(blob,allow_pickle=False) as raw:
        z,route,chain,wet,owner,station = [raw[k] for k in ('drainage_elevation_m','raw_route_yx','chainage_m',
                                                           'receiving_water','tile_owner','first_trunk_station')]
    state = doc['state']
    transform = state['sources']['transform']
    require(digest(root/transform['path']) == transform['sha256'], 'Physical metric changed')
    recv,_ = downhill(z,box,NativeTransform.from_json(root/transform['path']))
    finite = np.isfinite(z)
    points = np.argwhere(finite)+box[:2]
    cells = np.flatnonzero(finite)
    trunk = np.ravel_multi_index((route-box[:2]).T,z.shape)
    require(route[0].tolist()==case['source_yx'] and route[-1].tolist()==case['shore_yx']==state['ruled_leg']['ledger_point_yx'],
            'Native endpoints differ')
    compare(name,'trunk receiver',recv[trunk],np.r_[trunk[1:],trunk[-1]],route)
    compare(name,'physical terminal',terminals(recv)[cells],np.full(len(cells),trunk[-1]),points)
    same_points(name,'marine',np.argwhere(finite & wet)+box[:2],[route[-1]])
    compare(name,'partition water',classes[a:c,b:d][finite]==0,wet[finite],points)
    compare(name,'marine stage',z.ravel()[trunk[-1:]],np.zeros(1,z.dtype),route[-1:])
    by_cell = {cell:i for i,cell in enumerate(trunk)}
    first = []
    for cell in cells:
        while cell not in by_cell:
            parent = recv[cell]
            if z.flat[parent] >= z.flat[cell]:
                raise CellMismatch(name,'first trunk station',np.array(np.unravel_index(cell,z.shape))+box[:2],'non-descending edge')
            cell = parent
        first.append(by_cell[cell])
    compare(name,'first station',station[finite],first,points)
    bins = ((chain[-1]-chain)/(case['span_km']*1000)).astype(int)
    station_tiles = np.searchsorted(np.unique(bins),bins)
    compare(name,'river tile owner',owner[finite],station_tiles[first],points)
    size = catalog['block_px']
    district = blocks[np.arange(a,c)[:,None]//size,np.arange(b,d)[None,:]//size].astype(int)
    district[wet] = 0
    names = {i:r['district_instance_id'] for i,r in enumerate(catalog['instances'],1)}
    names[0] = 'marine'
    tiles = state['trunk_tiles']
    halo_counts = np.zeros(z.shape,int)
    halos,expected_batches,seams,reads = {},[],[],set()
    for t in tiles:
        tid = t['tile_id']
        core = finite & (owner == tid)
        expected_batches.extend((tid,int(i)) for i in np.unique(district[core]))
        halo = maximum_filter(core,size=2*t['halo_cells']+1,mode='constant',cval=False) & finite
        halos[tid] = np.argwhere(halo)+box[:2]
        halo_counts += halo
        y,x,Y,X = t['local_read_bbox']
        ids = blocks[(a+y)//size:(a+Y-1)//size+1,(b+x)//size:(b+X-1)//size+1]
        reads.update(names[int(i)] for i in np.unique(ids) if i>0)
        src = np.flatnonzero(core)
        cross = src[owner.ravel()[recv[src]] != tid]
        expected = trunk[t['last_station']:t['last_station']+1] if tid else []
        same_points(name,'tile exit',np.column_stack(np.unravel_index(cross,z.shape))+box[:2],
                    np.column_stack(np.unravel_index(np.asarray(expected,dtype=int),z.shape))+box[:2])
        for cell in cross:
            dest = recv[cell]
            p = np.unravel_index(dest,z.shape)
            yx = (np.asarray(p)+box[:2]).tolist()
            if dest != trunk[t['exit_station']] or owner[p] != tid-1 or z[p] != t['exit_height_m'] or not halo[p]:
                raise CellMismatch(name,'shared receiving cell',yx,'saved physical tile handoff differs')
            seams.append(dict(tile=tid,donor_yx=(np.array(np.unravel_index(cell,z.shape))+box[:2]).tolist(),
                              receiver_yx=yx,receiver_tile=tid-1,height_m=float(z[p])))
    require(sorted(reads)==case['district_blocks_in_tile_read_boxes'],'Read-window districts differ')
    records = {}
    sequences = {}
    for job,mode in [('clean_r1','forward'),('clean_r1','reverse'),('prefix_r1','restart'),('resume_r1','restart')]:
        path = D/job/'out'/name/mode
        report = reports[job]['cases'][name][mode]
        chain_records = CheckpointStore(path,report['signature'],max_entries=len(expected_batches),max_blob_bytes=250000).recover()
        ids = [(r['state']['tile'],r['state']['district']) for r in chain_records]
        expected = expected_batches[::-1] if mode=='reverse' else expected_batches
        k = len(expected)//2
        require(ids == (expected[:k] if job=='prefix_r1' else expected)
                and report['reused'] == ([list(v) for v in expected[:k]] if job=='resume_r1' else [])
                and report['built'] == [list(v) for v in (ids[k:] if job=='resume_r1' else ids)]
                and report['complete'] == (job!='prefix_r1') and report['read_districts']==sorted(reads),
                f'{name} {job}/{mode} dispatch order or prefix disposition differs')
        sequences[job+'/'+mode] = [digest(path/f'commit-{i+1:06}.json') for i in range(len(ids))]
        seen = []
        for r,(tid,did) in zip(chain_records,ids):
            require(r['state']==dict(case=name,tile=tid,district=did,writer=names[did]), 'District job identity differs')
            key = (tid,did)
            core = finite & (owner==tid) & (district==did)
            with np.load(path/r['blob']['path'],allow_pickle=False) as f:
                p = f['yx']
                same_points(name,'unique writer',p,np.argwhere(core)+box[:2])
                seen.extend(map(tuple,p))
                idx = tuple((p-box[:2]).T)
                dest = recv.reshape(z.shape)[idx]
                q = np.column_stack(np.unravel_index(dest,z.shape))+box[:2]
                compare(name,'owned height',f['height'],z[idx],p)
                compare(name,'physical receiver',f['receiver_yx'],q,p)
                compare(name,'receiving height',f['receiver_height'],z.ravel()[dest],q)
                compare(name,'receiving tile',f['receiver_tile'],owner.ravel()[dest],q)
                compare(name,'receiving district',f['receiver_district'],district.ravel()[dest],q)
                shared = f['halo_yx']
                same_points(name,'tile halo',shared,halos[tid])
                compare(name,'halo elevation',f['halo_height'],z[tuple((shared-box[:2]).T)],shared)
            if mode=='forward':
                records[key] = r['blob']['sha256']
            else:
                require(records[key]==r['blob']['sha256'], f'{name} saved district batch identity differs')
        if job!='prefix_r1':
            same_points(name,'all finite writers',seen,points)
    forward = sequences['clean_r1/forward']
    prefix = sequences['prefix_r1/restart']
    require(0<len(prefix)<len(forward) and sequences['resume_r1/restart']==forward
            and prefix==forward[:len(prefix)], 'Persisted prefix or completed forward chain differs')
    return dict(finite=len(points),land_writers=dict(Counter(names[int(v)] for v in district[finite & ~wet])),
                marine_cells=int((finite & wet).sum()),source_yx=route[0].tolist(),shore_yx=route[-1].tolist(),
                stage_m=float(z.flat[trunk[-1]]),read_districts=sorted(reads),tiles=len(tiles),
                shared_native_cells=int((halo_counts>1).sum()),seams=seams,writer_batches=len(expected_batches),
                reused_batches=len(prefix),resumed_batches=len(forward)-len(prefix),
                native_points_heights_receivers_sha256=hashlib.sha256(points.tobytes()+z[finite].tobytes()+recv[cells].tobytes()).hexdigest())


def run(root,out):
    bundle=read(BUNDLE)
    for case in bundle['cases']:
        declared.require_inside('lp',case['bbox'],root=root)
    require(declared.record()['saved_bundle_sha256']==digest(BUNDLE),'Saved companion gate required')
    q = read(QUEUE)
    ticket = next(t for t in q['tickets'] if t['id'] == release.TICKET)
    closes = read(D/'RELEASE.json')['acknowledged_closes']
    require(release.acknowledged(q,ticket,closes) and not release.acknowledged(q,ticket,closes[::-1])
            and not release.acknowledged(q,ticket | {'id':'LP-T003'},closes)
            and not release.acknowledged(q,ticket | {'depends_on':[]},closes)
            and not release.acknowledged(q | {'cycle':q['cycle'] | {'gate_exceptions':1}},ticket,closes),
            'Release acknowledgement exceeds the bounded successor')
    suite = unittest.defaultTestLoader.loadTestsFromNames([
        'world_model.tests.test_trunk_tiles', 'world_model.tests.test_obligations_gate.GateDecisions'])
    with (out/'SOFTWARE.txt').open('x',encoding='utf8') as log:
        tests = unittest.TextTestRunner(stream=log,verbosity=2).run(suite)
    require(tests.wasSuccessful() and tests.testsRun and not tests.skipped,'Affected software checks failed')
    src=read(PRIOR/'INDEX.json')['district_inputs']
    catalog=read(root/src['districts_json']['path'])
    with np.load(root/src['districts_npz']['path'],allow_pickle=False) as f:
        blocks=f['instance']
    with np.load(root/bundle['controls']['sources']['partition']['path'],allow_pickle=False) as f:
        classes=f['cls']
    reports={j:read(D/j/'out/DISPATCH.json') for j in ('clean_r1','prefix_r1','resume_r1')}
    require(reports['prefix_r1']['pid']!=reports['resume_r1']['pid'],'Restart requires a new process')
    cases={c['folder']:audit(root,c,catalog,blocks,classes,reports) for c in bundle['cases']}
    for basin in ('p12','p14'):
        require(cases[basin+'_30']['native_points_heights_receivers_sha256']==
                cases[basin+'_80']['native_points_heights_receivers_sha256'],basin+' physical strip differs between spans')
    write_new_json(out/'READBACK.json',dict(passed=True,bundle_sha256=digest(BUNDLE),cases=cases,
                   software_tests=tests.testsRun,skips=len(tests.skipped),
                   worker_pids={j:v['pid'] for j,v in reports.items()}))


if __name__=='__main__':
    p=argparse.ArgumentParser()
    for name in ('root','work','out'):
        p.add_argument('--'+name,type=Path,required=True)
    args=p.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    try:
        run(args.root,args.out)
    except CellMismatch as exc:
        write_new_json(args.out/'MISMATCH.json',exc.record)
        raise
