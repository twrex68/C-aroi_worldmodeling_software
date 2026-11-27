"""Read district outputs against independent vector/rectangle intersections and earlier water controls."""
import argparse
from collections import Counter
from hashlib import sha256
import json
import os
from pathlib import Path
import sys
import traceback

import numpy as np

from world_model.completion import canonical_bytes
from world_model.district_carver import execute
from world_model.lp_mega_rivers import REFERENCE, RIFT_APPROACH, RIFT_EDGE_ID, fitting_edge
from world_model.obligations import declared

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'mr27'))
from current_inputs import verify_inputs

BOX = [0,0,7572,8192]
GUIDE = {'mega_river_guide','mega_river_segment_index','mega_river_segment_fraction','mega_river_segment_yx'}


def read(path):
    return json.loads(path.read_bytes())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def journal(folder):
    path = folder/'journal/commit-000001.json'
    record = read(path)
    assert sha256(canonical_bytes(record['state'])).hexdigest() == record['signature']
    binary = path.parent / record['blob']['path']
    assert digest(binary) == record['blob']['sha256']
    with np.load(binary,allow_pickle=False) as packed:
        return record['state'],dict((k,packed[k]) for k in packed.files)


def clip(start, stop, box):
    # Intersect the segment with the four bounding half-planes independently
    # of the producer's traversal of native-grid faces.
    lower = np.array(box[:2])-.5
    upper = np.array(box[2:])-.5
    t0,t1 = 0.,1.
    for a,b,lo,hi in zip(start,stop,lower,upper):
        if a == b:
            if not lo <= a < hi:
                return None
        else:
            enter,exit = sorted(((lo-a)/(b-a),(hi-a)/(b-a)))
            t0,t1 = max(t0,enter),min(t1,exit)
    if t1>t0:
        return [t0,t1]
    for t, pt in ((0.,start),(1.,stop)):
        if ((lower <= pt) & (pt < upper)).all():
            return [t,t]
    return None


def verify_geometry(box,graph,metadata,fields):
    expected = {}
    expected_mask = np.zeros((box[2]-box[0],box[3]-box[1]),bool)
    visible = {}
    for node in graph['nodes']:
        y,x = np.floor(np.asarray(node['native_yx'])+.5).astype(int)
        if box[0] <= y < box[2] and box[1] <= x < box[3]:
            visible[node['id']] = (y,x)
            expected_mask[y-box[0],x-box[1]] = True
    for i,edge in enumerate(graph['edges']):
        points = np.asarray(edge['native_yx'])
        # Restrict only the independent oracle's work; the exact predicate below
        # still handles crossing the box without an interior source vertex.
        a,b = points[:-1],points[1:]
        relevant = ((np.maximum(a,b) >= np.subtract(box[:2],.5)) &
                    (np.minimum(a,b) < np.subtract(box[2:],.5))).all(axis=1)
        for j in np.flatnonzero(relevant):
            interval = clip(a[j],b[j],box)
            if interval is None:
                continue
            expected[(i,j)] = interval
            lower = np.maximum(np.floor(np.minimum(a[j],b[j])+.5).astype(int),box[:2])
            upper = np.minimum(np.floor(np.maximum(a[j],b[j])+.5).astype(int)+1,box[2:])
            for y in range(lower[0],upper[0]):
                for x in range(lower[1],upper[1]):
                    if clip(a[j],b[j],[y,x,y+1,x+1]) is not None:
                        expected_mask[y-box[0],x-box[1]] = True
    np.testing.assert_array_equal(fields['mega_river_guide'],expected_mask)
    keys = list(expected)
    np.testing.assert_array_equal(fields['mega_river_segment_index'],np.asarray(keys,dtype=int).reshape(-1,2))
    intervals = np.asarray(list(expected.values()),dtype=float).reshape(-1,2)
    np.testing.assert_allclose(fields['mega_river_segment_fraction'],intervals,rtol=0,atol=1e-11)
    for k, (i,j) in enumerate(keys):
        a,b = np.asarray(graph['edges'][i]['native_yx'][j:j+2])
        np.testing.assert_allclose(fields['mega_river_segment_yx'][k],a+intervals[k,:,None]*(b-a),rtol=0,atol=1e-9)
    codebook = {row['code']:row for row in metadata['edges']}
    assert set(codebook) == {i for i,_ in keys}
    for i,e in codebook.items():
        source = graph['edges'][i]
        assert all(e[key] == source[key] for key in ('id','component_id','from_node','to_node','system_id','flow') if key in source)
    assert set(visible) == set(metadata['nodes_in_window'])
    sources = {n['id']:n for n in graph['nodes']}
    assert all(val == sources[n['id']][key] for n in metadata['native_nodes'] for key,val in n.items())
    connected = {n for e in graph['edges'] for n in (e['from_node'],e['to_node'])}
    assert set(visible)-connected == set(metadata['isolated_point_ids'])
    return dict(segments=len(keys),guide_cells=int(expected_mask.sum()),edges=[e['id'] for e in codebook.values()])


def run(args):
    native = Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',BOX,root=native)
    verify_inputs()
    path = args.root/REFERENCE['path']
    assert digest(path) == REFERENCE['sha256']
    graph = read(path)
    edge=next(e for e in graph['edges'] if e['id']==RIFT_EDGE_ID)
    fitted,approach=fitting_edge(args.root,edge)
    assert approach==RIFT_APPROACH
    saved_approach=read(args.root/approach['path'])
    assert fitted['native_yx']==saved_approach['full_edge_native_yx'] and fitted['native_yx']!=edge['native_yx']
    assert [fitted['native_yx'][i] for i in (0,-1)]==[edge['native_yx'][i] for i in (0,-1)]
    nodes = {n['id']:np.asarray(n['native_yx']) for n in graph['nodes']}
    degrees = Counter(n for e in graph['edges'] for n in (e['from_node'],e['to_node']))
    groups = {}
    for e in graph['edges']:
        groups.setdefault(e['component_id'],[]).extend((e['from_node'],e['to_node']))
    selected = {n for n in nodes if degrees[n] == 0 or degrees[n] >= 3}
    for names in groups.values():
        selected.add(min(names,key=lambda n:(degrees[n],n)))

    def build(label,request):
        request_path = args.work/(label+'.json')
        request_path.write_bytes(canonical_bytes(request))
        state = execute(request_path,native,args.out/label)
        saved,fields = journal(args.out/label)
        assert saved == state and state['geography']['mega_rivers']['sha256']==REFERENCE['sha256']
        return state,fields

    cases = []
    samples = [(node,nodes[node],None) for node in sorted(selected)]
    # Include a point on every other edge, e.g. a long edge through internal lake
    # shoulders whose two terminals have graph degree two.
    for edge in graph['edges']:
        if {edge['from_node'],edge['to_node']}.isdisjoint(selected):
            line = np.asarray(edge['native_yx'])
            s = (len(line)-1)//2
            samples.append((None,(line[s]+line[s+1])*.5,edge['id']))
    for index,(node,point,edge_id) in enumerate(samples):
        y,x = np.floor(point+.5).astype(int).tolist()
        parent = None
        for radius in (10,3):
            box = [max(0,y-radius),max(0,x-radius),min(BOX[2],y+radius+1),min(BOX[3],x+radius+1)]
            state,fields = build(f'v{index}w{radius}',dict(schema='district-carver-lp-bindings-v1',operation='bind',native_bbox=box))
            summary = verify_geometry(box,graph,state['geography']['mega_rivers'],fields)
            assert fields['mega_river_guide'][y-box[0],x-box[1]]
            if node is not None:
                assert node in state['geography']['mega_rivers']['nodes_in_window']
            else:
                assert edge_id in summary['edges']
            if parent is not None:
                outer,before = parent
                selection = np.s_[box[0]-outer[0]:box[2]-outer[0],box[1]-outer[1]:box[3]-outer[1]]
                for k in (set(fields)-GUIDE)|{'mega_river_guide'}:
                    np.testing.assert_array_equal(fields[k],before[k][selection],strict=True)
            parent = (box,fields)
            cases.append(dict(node=node,degree=degrees[node] if node is not None else None,
                              edge_witness=edge_id,bbox=box,**summary))
    seen = {name for case in cases for name in case['edges']}
    assert seen == {e['id'] for e in graph['edges']}

    wy = HERE.parent/'wy27'
    receipt = wy/'checkpoint/RETENTION.json'
    assert digest(receipt)=='9993c25577045ebafc54471f5112be7c3cff4b3f790bf98cc7cf325d7835dd16'
    retained = {r['path']:r['sha256'] for r in read(receipt)['files']}
    previous = []
    for i,name in enumerate(('n0_4','n2_4','n3_4','n5_4')):
        folder = wy/'districtnorth_r2/out'/name
        old = folder/'journal/commit-000001.json'
        assert digest(old) == retained[old.relative_to(args.root).as_posix()]
        state,before = journal(folder)
        after,fields = build(f'p{i}',state['request'])
        assert set(fields) == set(before) | GUIDE
        for k,v in before.items():
            np.testing.assert_array_equal(fields[k],v,strict=True)
        assert state['layer_controls']['navigation'] == after['layer_controls']['navigation']
        previous.append(dict(name=name,fields=sorted(before),bbox=state['request']['native_bbox'],
                             north_guide_cells=int(np.isfinite(fields['northern_guide_stage_m']).sum()),
                             named_lake_cells=int(np.count_nonzero(fields['named_lake_id']))))
    return dict(source=REFERENCE,components_with_edges=len(groups),edges_checked=len(seen),
                nodes_checked=len(selected),windows=cases,
                protected_windows=previous,criteria='Independent rectangular segment clips and cell intersections; unchanged neighboring water and land fields; complete nested native footprints.')


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    for key in ('root','work','out'):
        parser.add_argument('--'+key,type=Path,required=True)
    args=parser.parse_args()
    args.out.mkdir(exist_ok=True,parents=True)
    try:
        (args.out/'RIVER_BINDINGS.json').write_text(json.dumps(run(args),indent=2)+'\n',encoding='utf-8')
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
