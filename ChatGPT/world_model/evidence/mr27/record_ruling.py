"""Record D-112 and its two subsequent clarifications with separate native sheet identities."""
import csv
import json
from pathlib import Path
import sys

import numpy as np

HERE=Path(__file__).resolve().parent
MODEL=HERE.parents[1]
ROOT=MODEL.parents[1]
OBL=MODEL/'obligations'
SOURCE=OBL/'records/lp_mega_rivers_20261127/RULING.md'
NET=HERE.parent/'ms27/network_r2/out'
FRAME=[0,0,7572,8192]
sys.path.insert(0,str(ROOT/'ChatGPT/terrain_registry_review_20261125/checks'))
from record_lp_routes import write_registry


def read(path):
    return json.loads(path.read_bytes())


def locator(graph, divides):
    margin=graph['map_registration']['locator_margin_native_px']
    edges={e['id']: e for e in graph['edges']}
    h,w=graph['native_shape']
    boxes=set()
    def include(points):
        xy=np.atleast_2d(points)
        y,x=np.floor(xy.min(axis=0)-margin).astype(int)
        yy,xx=np.ceil(xy.max(axis=0)+margin+1).astype(int)
        boxes.add((max(0,int(y)),max(0,int(x)),min(h,int(yy)),min(w,int(xx))))
    if divides:
        for lake in graph['divergent_lakes']:
            include(np.concatenate([edges[e]['native_yx'] for outlet in lake['outlets'] for e in outlet['edge_ids']]))
    else:
        for pts in (e['native_yx'] for e in edges.values()):
            for k in range(0,len(pts)-1,8):
                include(pts[k:k+9])
        for node in graph['nodes']:
            include(node['native_yx'])
    return dict(type='bboxes',yxyx_list=sorted(boxes),
                note=('Search envelope containing the branch valleys and intervening terrain. '
                      if divides else 'Course lookup envelopes subdivided along the authored trace. ')+
                     'Registration uncertainty is included. Final river widths and divide footprints depend on terrain.')


def register():
    doc=read(OBL/'REGISTRY.json')
    quotes=[(i,s[2:]) for i,s in enumerate(SOURCE.read_text(encoding='utf-8').splitlines(),1) if s.startswith('> ')]
    assert len(quotes)==3
    rows={r['obligation_id']:r for r in doc['obligations']}
    def add(key,sheets,quote,place,decision,carrier,loc,assets,replaces):
        line,words=quotes[quote]
        rows[key]=dict(obligation_id=key,source_id='D-112',date='2026-11-27',sheets=sheets,place=place,
                       decision=decision,values=[],source_file=SOURCE.relative_to(ROOT).as_posix(),source_line=line,
                       author_verbatim=words,status='CURRENT',status_reason=replaces,amended_by=None,carrier=carrier,
                       carrier_evidence='Signed map, two independent sheet registrations and native course controls. '
                                        'Terrain heights and hydrology are verified separately.',
                       locator=loc,named_artifacts=[p.relative_to(ROOT).as_posix() for p in assets],cited_in_governing=[])
    for sheet,slug,name,filename in [('lp','LP','Lishan and Palantine','MEGA_RIVERS.json'),
                                      ('arisca_ulthwain','AU','Arisca and Ulthwain','ARISCA_ULTHWAIN.json')]:
        asset=NET/filename
        graph=read(asset)
        assets=[SOURCE.parent/'author_map.png',asset]
        add('OBL-D112-'+slug+'-MEGA-RIVERS',[sheet],0,name+' marked mega-river systems',
            'Build every marked main branch along the drawn geography. Preserve connected sea, mountain and lake endpoints and traced forks. Add local meanders and terrain-generated tributaries.',
            'STAGED_CONTROL',locator(graph,False) if sheet=='lp' else None,assets,
            'Supplies the actual drawn courses. The earlier request for one to three lines does not limit the map. R25-4 and the November U7 decision on the separate discharge-ranked super river continue.')
        add('OBL-D112-'+slug+'-OUTLET-GRADES',[sheet],2,name+' marked divergent lake outlet valleys and divides',
            'Each outlet descends from its lake to the indicated coast. Hills, raised plains or plateaus between the outlet valleys account for their divergence.',
            'STAGED_CONTROL',locator(graph,True) if sheet=='lp' else None,assets,
            'Adds a specific positive terrain requirement at drawn split outlets. Preserves specific receiving waters, fixed water stages and independently drawn branches.')
    geo=read(OBL/'REGISTRY.json')['obligations']
    sheets=next(r['sheets'] for r in geo if r['obligation_id']=='OBL-R25-4')
    add('OBL-D112-LAKE-DIVERGENCE',sheets,1,'Large lakes, including both marked outlet lakes',
        'A large lake can discharge along more than one divergent river. Where the map specifies multiple coastal outlets, all are required.',
        'STANDING_RULE',dict(type='bbox',yxyx=FRAME,note='Sheet-wide lake-outlet rule on LP; applies by sheet elsewhere.'),
        [NET/'MEGA_RIVERS.json',NET/'ARISCA_ULTHWAIN.json'],
        'Standing permission for divergent lake outflow. The specific authored outlets take precedence over the general rule for an undrawn lake outlet. It supplies no fixed discharge split.')
    doc['obligations']=list(rows.values())
    write_registry(doc)
    saved={r['obligation_id']:r for r in read(OBL/'REGISTRY.json')['obligations'] if r['source_id']=='D-112'}
    with (OBL/'REGISTRY.csv').open(encoding='utf-8',newline='') as f:
        projected={r['obligation_id']:r for r in csv.DictReader(f) if r['source_id']=='D-112'}
    assert saved.keys()==projected.keys() and len(saved)==5
    for k,r in saved.items():
        assert (r['source_line'],r['author_verbatim']) in quotes
        assert all(projected[k][field]==str(r[field]) for field in ('decision','source_line','source_file','status','carrier'))


if __name__=='__main__':
    register()
