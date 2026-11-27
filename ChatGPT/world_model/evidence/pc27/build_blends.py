"""Resolve the D-110 plain portions on the exact native cells reviewed in D-109."""
import argparse
from collections import Counter
import json
import os
from pathlib import Path
import sys
import traceback

import numpy as np
from scipy import ndimage, sparse
from scipy.sparse.linalg import spsolve

from cearoi_native_geom_v1 import NativeTransform
from world_model.obligations import declared
from current_inputs import BOX, verify_inputs

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/'bd27'))
from block_sources import BP, OBL, PLAINS, RF, Sources, islands, lake_controls, load_geography, read
from check_blocks import artwork


EXPECTED = {(19,64):('LP-E025',698), (20,62):('LP-E025',196), (20,63):('LP-E025',79),
            (36,48):('LP-E024',2989), (44,22):('LP-E019',42)}
NAMES = ['A1 rolling','A2 lowland','level interior','A4 wet coastal','A5 mountain plain',
         'adjoining plain (subtype unconfirmed)']
GENERIC = len(NAMES)
SCALE = 10000
TABLE = 'ChatGPT/world_model/evidence/hv27/current_r1/out/BLOCK_BINDINGS.json'
TABLE_SHA = '74ea36c4f55c55eb81da171116bac08b7b80f4e916606be482df12c286888476'
DIRECTIONS = ((-1,0),(1,0),(0,-1),(0,1))


def components_with_weights(target, donors, native_row, native_col, ns_km, ew_km):
    """Interpolate plain memberships across shared native faces, with protected faces insulated."""
    labels, number = ndimage.label(target)
    result = np.zeros((*target.shape,len(NAMES)),dtype=np.uint16)
    records = []
    for component in range(1, number+1):
        yy,xx = np.nonzero(labels == component)
        cells = list(zip(yy.tolist(),xx.tolist()))
        index = {p:i for i,p in enumerate(cells)}
        size = len(cells)
        rows, cols, values = [], [], []
        rhs = np.zeros((size,len(NAMES)))
        contacts = Counter()
        for i,(y,x) in enumerate(cells):
            degree = 0.
            for dy,dx in DIRECTIONS:
                ny,nx = y+dy,x+dx
                if not (0<=ny<target.shape[0] and 0<=nx<target.shape[1]):
                    raise ValueError('Blend component intersects outer source window')
                # Conductance is shared-face length / centre distance on the rotated-free LP grid.
                conductance = ((ew_km[y]+ew_km[ny])/(ns_km[y]+ns_km[ny]) if dy
                               else ns_km[y]/ew_km[y])
                if (ny,nx) in index:
                    rows.append(i)
                    cols.append(index[ny,nx])
                    values.append(-conductance)
                elif donors[ny,nx]:
                    code = int(donors[ny,nx])
                    rhs[i,code-1] += conductance
                    contacts[(int((ny+native_row)//BP),int((nx+native_col)//BP),code)] += 1
                else:
                    continue
                degree += conductance
            rows.append(i)
            cols.append(i)
            values.append(degree)
        active = sorted({code for _,_,code in contacts})
        residual = 0.
        if len(active) <= 1:
            # A plain pocket with no qualified shared face remains part of the
            # encompassing D09 plain. It cannot qualify a particular subtype.
            result[yy,xx,(active[0] if active else GENERIC)-1] = SCALE
        else:
            matrix = sparse.csr_matrix((values,(rows,cols)),shape=(size,size))
            weights = spsolve(matrix.tocsc(),rhs)
            residual = float(np.max(np.abs(matrix@weights-rhs)))
            if (not np.isfinite(weights).all() or weights.min() < -1.e-8
                    or not np.allclose(weights.sum(axis=1),1.,rtol=0,atol=1.e-8) or residual>1.e-8):
                raise ValueError('Nonconservative adjoining-plain interpolation')
            weights = np.clip(weights,0.,1.) * SCALE
            digits = np.floor(weights).astype(int)
            remainder = np.argsort(-(weights-digits),axis=1,kind='stable')
            for i,missing in enumerate(SCALE-digits.sum(axis=1)):
                digits[i,remainder[i,:missing]] += 1
            result[yy,xx] = digits
        records.append(dict(native_first_yx=[native_row+cells[0][0],native_col+cells[0][1]],cells=size,
            contact_faces=[[y,x,c,n] for (y,x,c),n in sorted(contacts.items())],
            rule='shared plain faces' if active else 'enclosing D09 plain; no qualified shared face',
            maximum_harmonic_residual=residual))
    assert np.array_equal(result.sum(axis=2),target.astype(np.uint32)*SCALE)
    return result, records


def encode(block_y,block_x,instance,weights):
    mask = weights.any(axis=2)
    spans = []
    for y,row in enumerate(mask):
        edges = np.flatnonzero(np.diff(row.astype(int),prepend=0,append=0))
        for a,b in edges.reshape(-1,2):
            spans.append([int(block_y*BP+y),int(block_x*BP+a),int(block_x*BP+b)])
    cells=int(mask.sum())
    assert sum(b-a for _,a,b in spans) == cells
    return dict(instance=instance,block_y=block_y,block_x=block_x,cells=cells,spans=spans,
                weights=weights[mask].astype(int).tolist())


def field(s,table,rel,key):
    path=s.file(rel,expected=table['source_sha256'][rel])
    with np.load(path,allow_pickle=False) as f:
        return f[key]


def run(branch,data):
    s=Sources(branch,data)
    table=read(s.file(TABLE,local=True,expected=TABLE_SHA))
    reviewed={(r['block_y'],r['block_x']):(r['instance'],r['unresolved_cells'])
              for r in table['residual_high_plain_blocks'] if r['unresolved_cells']}
    assert reviewed==EXPECTED
    proposals=read(s.file(PLAINS,local=True,expected=table['source_sha256'][PLAINS]))
    historical={(r[1],r[2]):r[4] for r in proposals['blocks']}
    assert all(historical[key]=='high plain: fjordland to confirm' for key in EXPECTED)
    cols=table['columns']
    blocks={(r[0],r[1]):dict(zip(cols,r,strict=True)) for r in table['rows']}
    rules={r['obligation_id']:r for r in read(s.file(OBL+'REGISTRY.json',local=True))['obligations']}
    geo=load_geography(s)
    named,raise_mask,lake_country=lake_controls(s,rules)
    island_ids,_=islands(s,geo['dry'])
    ranges=field(s,table,RF+'ranges_20260918_v3/lp_ranges.npz','range_id')
    rough=field(s,table,RF+'uplift_field_20260927_v2_lp/lp_uplift_field.npz','region_id')
    reg_file=RF+'c1/refit_drymatched_20260918/lp/candidate_transform.json'
    transform=NativeTransform.from_json(s.file(reg_file,expected=table['source_sha256'][reg_file]))
    map_dir=OBL+'records/lp_geology_20261127/'
    for name in ('source_masks.json','registration.json','author_map.png'):
        s.file(map_dir+name,local=True,expected=table['map_provenance'][name])
    image,iy,ix=artwork(branch/map_dir)
    outputs, component_sets=[],[]
    for instance in sorted({v[0] for v in EXPECTED.values()}):
        keys=[k for k,v in EXPECTED.items() if v[0]==instance]
        top,left=(min(k[i] for k in keys)-1 for i in (0,1))
        bottom,right=(max(k[i] for k in keys)+2 for i in (0,1))
        ys,xs=top*BP,left*BP
        win=np.s_[ys:bottom*BP,xs:right*BP]
        sy,sx=iy[ys:bottom*BP],ix[xs:right*BP]
        inside_y,inside_x=(sy>=0)&(sy<image.shape[0]),(sx>=0)&(sx<image.shape[1])
        painted=np.zeros((len(sy),len(sx)),np.uint8)
        painted[np.ix_(inside_y,inside_x)]=image[np.ix_(sy[inside_y],sx[inside_x])]
        # Original residual used (old accepted bits != 0) OR either detailed
        # outline. Algebraically that is the two substrate bits OR either outline.
        plain=(geo['dry'][win] & (named[win]==0) & geo['ledger_land'][win]
               & (geo['classes'][win]==12) & (island_ids[win]==0) & ~geo['fjord'][win]
               & ~geo['rift'][win] & (rough[win]==0) & (ranges[win]==0)
               & ~lake_country[win] & ((painted&3)==0))
        donors=np.zeros(plain.shape,np.uint8)
        target=np.zeros(plain.shape,bool)
        for by in range(top,bottom):
            for bx in range(left,right):
                owner=blocks.get((by,bx))
                if owner is None or owner['class']!='D09':
                    continue
                area=np.s_[(by-top)*BP:(by+1-top)*BP,(bx-left)*BP:(bx+1-left)*BP]
                if (by,bx) in keys:
                    if owner['instance']!=instance or int(plain[area].sum())!=EXPECTED[by,bx][1]:
                        raise ValueError(f'D-109 residual ownership differs at {instance} {by}/{bx}')
                    target[area]=plain[area]
                    continue
                label=owner['plain_proposal']
                code=NAMES.index(label)+1 if label in NAMES else GENERIC
                donors[area][plain[area]]=code
        # R138's fine interior raise remains effective if present. It is a
        # different datum control from the original lake-country exclusion.
        if np.any(target&raise_mask[win]):
            raise ValueError('A D-110 transition would cover the specific R138 interior raise')
        donors[raise_mask[win]]=0
        lat,_=transform.latlon(np.arange(ys,bottom*BP),xs)
        dy,dx=transform.step_km(lat)
        weights,components=components_with_weights(target,donors,ys,xs,dy,dx)
        component_sets.append(dict(instance=instance,components=components))
        for by,bx in keys:
            part=weights[(by-top)*BP:(by+1-top)*BP,(bx-left)*BP:(bx+1-left)*BP]
            outputs.append(encode(by,bx,instance,part))
    assert sum(b['cells'] for b in outputs)==4004
    # All shared historical geography must still have its reviewed identity.
    for path,sha in s.ids.items():
        if path in table['source_sha256'] and path!=OBL+'REGISTRY.json' and table['source_sha256'][path]!=sha:
            raise ValueError('Reviewed source changed: '+path)
    return dict(schema='lp-adjoining-plain-blends-v1',authority='D-110',obligation_id='OBL-D110-PLAIN-BLENDS',
        native_shape=[7572,8192],block_width=BP,weight_scale=SCALE,codes={i:n for i,n in enumerate(NAMES,1)},
        native_cells=4004,blocks=sorted(outputs,key=lambda b:(b['block_y'],b['block_x'])),
        components=component_sets,source_sha256=s.ids,
        semantics='The blend into adjoining plains is ruled. Candidate subtype weights use the measured D09 block proposals on unobstructed, face-connected class-12 plain, wherever present. All other terrain faces have zero influence. A landlocked plain pocket with no qualifying donor inherits the encompassing D09 class; its subtype is unspecified. The weights describe form membership and grant no new elevation or drainage direction.')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ('root','work','out'):
        parser.add_argument('--'+name,type=Path,required=True)
    args=parser.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    try:
        data=Path(os.environ['CEAROI_ROOT']).resolve(strict=True)
        declared.require_inside('lp',BOX,root=data)
        verify_inputs()
        result=run(args.root,data)
        (args.out/'BLENDS.json').write_text(json.dumps(result,ensure_ascii=False,separators=(',',':'),
                                                      allow_nan=False)+'\n',encoding='utf-8')
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
