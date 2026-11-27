"""Verify D-110 through the production district entry using the underlying native sources."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import traceback

import numpy as np

from current_inputs import BOX, HERE, MODEL, TABLE, digest, read, verify_inputs
from build_blends import EXPECTED, NAMES, components_with_weights
from check_blocks import artwork
from world_model.district_carver import execute
from world_model.obligations import declared


BLEND = HERE/'blends_r1/out/BLENDS.json'
SIGNED = 'e563aeeb9c65405663d41ead00a6d191674ae8a100a63b9e773f2bf1d0ceb908'
GEO = MODEL/'obligations/records/lp_geology_20261127'
RF = 'v3_new_world/modeling/intermediates/rf1/'


def analytic_test(n):
    # 3 then 7 target cells between two pure plain contacts. Insulated sides
    # and uniform spacing give exact linear weights; the detached pocket has
    # no face-contact donor even though it has a diagonally touching one.
    target=np.zeros((7,n+4),bool)
    donor=np.zeros(target.shape,np.uint8)
    target[2,2:n+2]=True
    donor[2,1]=1
    donor[2,n+2]=2
    target[5,2]=True
    donor[4,1]=3
    weights,components=components_with_weights(target,donor,0,0,np.ones(7),np.ones(7))
    r=10000*np.arange(1,n+1)/(n+1)
    np.testing.assert_array_equal(weights[2,2:n+2,1],r)
    np.testing.assert_array_equal(weights[2,2:n+2,0],10000-r)
    np.testing.assert_array_equal(weights[5,2],[0,0,0,0,0,10000])
    assert len(components)==2 and not weights[~target].any()


def source_arrays(root,table):
    sources=table['source_sha256']
    def array(rel,key):
        original=root/rel
        assert digest(original)==sources[rel]
        with np.load(original,allow_pickle=False) as b:
            return b[key]
    part=RF+'partition_20260924_v17d_lp/lp_partition.npz'
    cls=array(part,'cls')
    land=(cls>=4)&(array(part,'lake_id')==0)
    dry_plain=(cls==12)&array(part,'land_final')&land
    rough=array(RF+'uplift_field_20260927_v2_lp/lp_uplift_field.npz','region_id')
    ranges=array(RF+'ranges_20260918_v3/lp_ranges.npz','range_id')
    dry_plain&=(rough==0)&(ranges==0)
    fjord=array(RF+'fjord_districts_20261002_v1/fjord_districts.npz','lp').astype(bool)
    rel=RF+'heights_v16_20260923_v12/authored_floor_outline_native.npy'
    assert digest(root/rel)==sources[rel]
    rift=np.zeros(land.shape,bool)
    rift[2254:3643,4537:5926]=np.unpackbits(np.load(root/rel,allow_pickle=False),
                                              count=1389**2).reshape(1389,1389)
    return land,dry_plain,fjord,rift,artwork(GEO)


def map_in_box(raw,box):
    image,iy,ix=raw
    a,b,c,d=box
    rows,cols=iy[a:c],ix[b:d]
    source=np.zeros((c-a,d-b),np.uint8)
    y_ok=(rows>=0)&(rows<image.shape[0])
    x_ok=(cols>=0)&(cols<image.shape[1])
    source[np.ix_(y_ok,x_ok)]=image[np.ix_(rows[y_ok],cols[x_ok])]
    return source,y_ok[:,None]&x_ok[None,:]


def read_asset(doc):
    all_weights={}
    for block in doc['blocks']:
        cursor=0
        for y,x0,x1 in block['spans']:
            for x in range(x0,x1):
                assert (y,x) not in all_weights
                all_weights[y,x]=block['weights'][cursor]
                cursor+=1
        assert cursor==block['cells']==EXPECTED[block['block_y'],block['block_x']][1]
    assert len(all_weights)==4004 and set(doc['codes'].values())==set(NAMES)
    return all_weights


def box_for(y,x,grow):
    return [max(y-grow,0),max(x-grow,0),min(y+grow+1,BOX[2]),min(x+grow+1,BOX[3])]


def check_window(args,native,assets,weights,name,box):
    declared.require_inside('lp',box,root=native)
    a,b,c,d=box
    request={'schema':'district-carver-lp-bindings-v1','operation':'bind','native_bbox':box}
    profile=args.work/(name+'.json')
    profile.write_text(json.dumps(request),encoding='utf-8')
    case=args.out/name
    state=execute(profile,native,case)
    journal=case/'journal/commit-000001.json'
    commit=read(journal)
    assert commit['state']==state and state['request']==request and state['outline_authority']=='D-110'
    signature=json.dumps(state,ensure_ascii=False,separators=(',',':'),sort_keys=True,allow_nan=False).encode()
    assert sha256(signature).hexdigest()==commit['signature']
    blob=journal.parent/commit['blob']['path']
    assert digest(blob)==commit['blob']['sha256'] and blob.stat().st_size==commit['blob']['bytes']
    with np.load(blob,allow_pickle=False) as archive:
        fields={k:archive[k] for k in archive}
    land,dry_plain,fjord,rift,raw=assets
    win=np.s_[a:c,b:d]
    dry=land[win]
    f,r=fjord[win],rift[win]
    source,coverage=map_in_box(raw,box)
    expected=np.where(dry,(source&3)|(8*f.astype('u1'))|(4*r.astype('u1')),0)
    difference=np.where(coverage&dry,(source^expected)&12,0)
    for field,value in [('land',dry),('source_bits',source),('covered',coverage),('bound_bits',expected),
                        ('disagreement_bits',difference),('fjord_district',f),('rift_floor',r)]:
        np.testing.assert_array_equal(fields[field],value)
    assert not fields['held_bits'].any()
    assert state['fine_control_disagreement_cells']==np.count_nonzero(difference)
    blend=np.zeros((*expected.shape,6),np.uint16)
    for (y,x),mix in weights.items():
        if a<=y<c and b<=x<d:
            blend[y-a,x-b]=mix
    np.testing.assert_array_equal(fields['adjoining_plain_weights'],blend)
    active=blend.any(axis=2)
    np.testing.assert_array_equal(fields['adjoining_plain_blend'],active)
    np.testing.assert_array_equal(blend.sum(axis=2),10000*active)
    assert state['adjoining_plain_cells']==int(active.sum())
    assert state['geography']['adjoining_plain_blends']['sha256']==SIGNED
    assert not state['real_unit_generated'] and not state['scientific_acceptance']
    return fields


def check(args):
    native=Path(os.environ['CEAROI_ROOT']).resolve(strict=True)
    declared.require_inside('lp',BOX,root=native)
    manifest=verify_inputs()
    for n in (3,7):
        analytic_test(n)
    summary_path=HERE/'current_r1/out/TERRAIN_SUMMARY.json'
    summary=read(summary_path)
    assert summary['registry_sha256']==manifest['registry_sha256'] and summary['unresolved_review_cells']==0
    assert read(HERE/'current_r1_owner.result.json')['exit_code']==read(HERE/'blends_r1_owner.result.json')['exit_code']==0
    assert digest(BLEND)==SIGNED
    asset=read(BLEND)
    weights=read_asset(asset)
    old=read(TABLE)
    original={tuple(row[:2]):dict(zip(old['columns'],row,strict=True)) for row in old['rows']}
    assets=source_arrays(native,old)
    verdicts=[]
    windows=0
    for by,bx in sorted(EXPECTED):
        owner,count=EXPECTED[by,bx]
        row=original[by,bx]
        assert row['instance']==owner and not any(row[k] for k in ('island_bodies','lake_country_cells','named_water_cells','raise_cells'))
        a,b=by*96,bx*96
        box=[a,b,a+96,b+96]
        name=f'b{by}_{bx}'
        large=check_window(args,native,assets,weights,name,box)
        source,_=map_in_box(assets[-1],box)
        win=np.s_[a:a+96,b:b+96]
        # Reconstruct the old original residual directly, using raw protected
        # masks. All 5 reviewed blocks have zero island or lake-country area.
        direct=assets[1][win] & ~assets[2][win] & ~assets[3][win] & ((source&3)==0)
        np.testing.assert_array_equal(large['adjoining_plain_blend'],direct)
        assert int(direct.sum())==count
        y,x=np.argwhere(direct)[count//2].tolist()
        clipped=[a+max(y-3,0),b+max(x-3,0),a+min(y+4,96),b+min(x+4,96)]
        small=check_window(args,native,assets,weights,name+'_inner',clipped)
        nested=np.s_[clipped[0]-a:clipped[2]-a,clipped[1]-b:clipped[3]-b]
        for key in large:
            np.testing.assert_array_equal(large[key][nested],small[key])
        windows+=2
        verdicts.append(dict(instance=owner,block=[by,bx],matched_native_cells=count,nested_bbox=clipped))
    # A request across the 20/62 to 20/63 seam uses the same asset coordinates.
    check_window(args,native,assets,weights,'b20_shared',[20*96,63*96-4,21*96,63*96+4])
    windows+=1
    counts=summary['detailed_membership_and_blends']
    names={'fine_fjord_only','coarse_fjord_only','fine_rift_only','coarse_rift_only','uplift_fjord','water_in_fine'}
    assert names<=summary['witnesses'].keys() and all(counts[k]>0 for k in names)
    if counts.get('fine_beyond_map',0):
        assert 'fine_beyond_map' in summary['witnesses']
    witnesses=dict(summary['witnesses'])
    hydro=read(HERE.parent/'hv27/current_r1/out/CURRENT_READBACK.json')
    for name,r in hydro['lakes'].items():
        witnesses['lake_'+name]=r['deepest_native_yx']
    cases={}
    for name,(y,x) in witnesses.items():
        box=box_for(y,x,3)
        fields=check_window(args,native,assets,weights,name,box)
        index=(y-box[0],x-box[1])
        src=int(fields['source_bits'][index])
        final=int(fields['bound_bits'][index])
        changed=int(fields['disagreement_bits'][index])
        if name.startswith(('coarse_','fine_')) and name!='fine_beyond_map':
            bit=8 if 'fjord' in name else 4
            assert changed&bit and bool(src&bit)==name.startswith('coarse_') and bool(final&bit)==name.startswith('fine_')
        elif name=='uplift_fjord':
            assert final&9==9
        elif name=='water_in_fine':
            assert not fields['land'][index] and final==0
        elif name=='fine_beyond_map':
            assert not fields['covered'][index] and final&12 and not changed
        elif name.startswith('lake_'):
            lake=hydro['lakes'][name.removeprefix('lake_')]
            assert fields['design_stage_m'][index]==lake['shoreline_m'] and final==0
            assert np.isclose(fields['design_bed_m'][index],lake['design_minimum_bed_m'],rtol=0,atol=1e-8)
        cases[name]=dict(native_yx=[y,x],source=src,assigned=final,disagreement=changed)
        windows+=1
    return dict(registry_sha256=manifest['registry_sha256'],asset_sha256=SIGNED,table_sha256=summary['block_table_sha256'],
                windows=windows,checked_blend_cells=sum(v['matched_native_cells'] for v in verdicts),
                blocks=verdicts,witnesses=cases,all_blob_hashes_exact=True,all_native_fields_consistent=True,
                interpolation_fixture_lengths=[3,7],real_height_attempts=0)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for field in ('root','work','out'):
        p.add_argument('--'+field,type=Path,required=True)
    args=p.parse_args()
    args.out.mkdir(exist_ok=True,parents=True)
    try:
        (args.out/'ENTRY_CHECK.json').write_text(json.dumps(check(args),indent=2)+'\n',encoding='utf-8')
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
