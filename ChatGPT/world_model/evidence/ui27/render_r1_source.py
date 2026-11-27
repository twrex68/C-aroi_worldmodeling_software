"""Package the existing signed plate and individually verified place records for offline review."""
import argparse
import base64
import io
import json
import os
from pathlib import Path

import numpy as np
from PIL import Image
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json

HERE=Path(__file__).resolve().parent
EVIDENCE=HERE.parent
PLATE=EVIDENCE/'bp27/annotate_r1/out/LP_TERRAIN_BINDINGS.png'
GEO=EVIDENCE/'bi27'
PLACES=EVIDENCE/'ls27/places_r1/out/PLACES.json'
D114=EVIDENCE/'pr27/check_r1/out/CHECK.json'
# Both the raster and its georeferencing are carried as published on the earlier approved plate.
PLATE_SHA='9a3ab65ff9ccdf70431185a8b862decbc5b039ffd3f5235c6f62b72fcb2de678'


def title(key):
    return key.replace('_',' ').strip().capitalize()

def river_label(key):
    if key.endswith('CARGO-PASSING'):
        return 'Inland cargo waterway'
    if 'D112-LP-' in key:
        return 'Marked mega-river system' if key.endswith('MEGA-RIVERS') else 'Downhill route to the indicated coast'
    return key.split('-')[-1]+' basin or outlet'


def build(out):
    declared.require_inside('lp',[0,0,7572,8192],root=Path(os.environ['CEAROI_ROOT']))
    approval=load_json(D114)
    assert declared.record()['registry_sha256']==approval['registry_sha256']
    annotation=load_json(PLATE.with_name('ANNOTATION.json'))
    assert file_identity(PLATE)['sha256']==annotation['plate_sha256']==PLATE_SHA
    assert annotation['dimensions_px']==[3100,2490]
    assert load_json(D114)['status']=='PASS'
    source=GEO/'blocks_r2/out/BLOCK_REVIEW.json'
    review=load_json(source)
    old=load_json(PLACES)
    assert review['registry_sha256']==approval['registry_sha256']
    masks_file=source.with_name('BLOCK_MASKS.npz')
    assert file_identity(masks_file)['sha256']==review['mask_sha256']
    with np.load(masks_file,allow_pickle=False) as archive:
        masks=dict(zip(map(tuple,archive['block_yx']),archive['cells'],strict=True))
    addresses={(r['instance'],*r['block_yx']) for r in old['blocks']}
    assert {(r['district'],r['row'],r['col']) for r in review['blocks']}==addresses
    assert len(addresses)==len(review['blocks'])==225
    rows=[]
    for r in review['blocks']:
        assert r['id']==f"{r['row']}/{r['col']}" and r['decision_status']=='pending_individual_review'
        assert r['ordinary_cells']+r['excluded_plain_cells']==r['dry_plain_cells']
        notes=[]
        for key,n in r['overlaps'].items():
            if n:
                notes.append(f'{title(key)} · {n:,} of the plain cells')
        for key,n in r['native_classes'].items():
            if key!='plain' and n:
                notes.append(f'{title(key)} · {n:,} other native cells')
        features=r['features']
        for category, prefix in [('rough_regions','Rough-country region '),('ranges','Range '),('islands','Island '),('named_water','Lake ')]:
            for name,n in features[category].items():
                notes.append(f'{prefix}{name} · {n:,} cells in the block')
        routes=[f'{river_label(key)} · {n:,} cells in the search area' for key,n in r['search'].items() if n]
        routes.extend('Authored river '+name for name in features['mapped_rivers'])
        routes.extend(f'{name} · {n:,} cells in the tested terrain' for name,n in features['built_outlets'].items())
        nearby=[]
        for item in r['neighbours']:
            label=item.get('proposal') or item.get('class') or 'See mapped terrain'
            location=' · '.join(str(t) for t in (item['face'].capitalize(),item.get('district'),item.get('id')) if t)
            nearby.append(f'{location} · {label} (map label)')
        flags=masks[r['row'],r['col']]
        assert int((flags==1).sum())==r['ordinary_cells'] and int((flags>1).sum())==r['excluded_plain_cells']
        # A transparent overlay on the existing plate, using only the verified flags for this block.
        rgba=np.zeros((*flags.shape,4),np.uint8)
        rgba[flags==1]=[0,116,105,175]
        rgba[flags>1]=[166,66,25,152]
        icon=io.BytesIO()
        Image.fromarray(rgba).save(icon,'PNG')
        overlay='data:image/png;base64,'+base64.b64encode(icon.getvalue()).decode('ascii')
        row=dict(r,featureLabels=notes,routeLabels=routes,neighbourLabels=nearby,
                 cellOverlay=overlay,
                 countNote='Terrain layers can overlap. Each protected ordinary-plain cell is set aside only once.')
        rows.append(row)
    data=dict(blocks=sorted(rows,key=lambda r:(r['row'],r['col'])),
              longitude_span=annotation['extent_nwse'][3]-annotation['extent_nwse'][1])
    template=(HERE/'review_template.html').read_text(encoding='utf-8')
    for needle in ('__EXISTING_PLATE__','__BLOCK_RECORDS__'):
        assert template.count(needle)==1
    encoded='data:image/png;base64,'+base64.b64encode(PLATE.read_bytes()).decode('ascii')
    payload=json.dumps(data,ensure_ascii=False,separators=(',',':'),allow_nan=False).replace('<','\\u003c')
    artifact=out/'LP_BLOCK_REVIEW.html'
    artifact.write_text(template.replace('__EXISTING_PLATE__',encoded).replace('__BLOCK_RECORDS__',payload),
                        encoding='utf-8',newline='\n')
    result=dict(blocks=len(rows),districts=len({r['district'] for r in rows}),
                source=source.relative_to(EVIDENCE).as_posix(),source_sha256=file_identity(source)['sha256'],
                original_map_sha256=PLATE_SHA,artifact=file_identity(artifact),approved_blocks=0)
    (out/'ARTIFACT.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--out',type=Path,required=True)
    args,_=parser.parse_known_args()
    args.out.mkdir(parents=True,exist_ok=True)
    build(args.out)
