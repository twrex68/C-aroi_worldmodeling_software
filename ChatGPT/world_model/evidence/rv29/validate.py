"""Independently query the 795 footprint, check the full registry and verify the linked fine product."""
import argparse
import csv
import json
import os
from pathlib import Path
import numpy as np
from cearoi_native_geom_v1 import NativeTransform
from cearoi_metric_v1 import WORLD_LAT_MAX,wrap_dlon
from world_model.lp_fjord_terrain import inverse
from world_model.obligations import declared
from world_model.obligations.obligations_gate import evaluate
from world_model.obligations.registry_lib import Registry
from world_model.safe_io import file_identity
from prepare import HERE,ROOT,ACTIVE,KEY,read,digest,save

def check(out,active):
    data=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=data)
    package=HERE/'prepare_r1/out'
    proposal=read(package/'CANDIDATE.json')
    folder=ACTIVE if active else package
    reg,tab=folder/'REGISTRY.json',folder/'REGISTRY.csv'
    assert digest(reg)==proposal['registry_sha256'] and digest(tab)==proposal['csv_sha256']
    manifest=read(HERE/'BINDING_INPUTS.json')
    for fname,sha in manifest['files'].items():assert digest(ROOT/fname)==sha,fname
    desired=read(HERE/'OBLIGATIONS_READBACK.json')
    assert digest(HERE/'BINDING_INPUTS.json')==desired['binding_inputs_sha256']
    ok,proof=evaluate(str(data),desired,str(reg));assert ok,proof['refusals']
    rendered=Registry(str(data),str(reg));rows={v['obligation_id']:v for v in rendered.rows}
    if active:
        assert declared.record()['registry_sha256']==proposal['registry_sha256']
    else:
        assert [q for q in rendered.rows if q['obligation_id']!=KEY]==read(ACTIVE/'REGISTRY.json')['obligations']
        assert declared.record()['registry_sha256']==proposal['source_registry_sha256']==digest(ACTIVE/'REGISTRY.json')
    row=rows[KEY];source=ROOT/row['source_file']
    assert source.read_text(encoding='utf8').splitlines()[row['source_line']-1]=='> '+row['author_verbatim']
    with tab.open(newline='',encoding='utf8') as stream:
        all_rows=list(csv.DictReader(stream))
    assert len(all_rows)==len(rows)==423
    for rec in all_rows:
        r=rows[rec['obligation_id']]
        expected=dict(r,sheets=' '.join(r['sheets']),values='; '.join(map(str,r['values'])),has_locator=bool(r['locator']))
        assert all(rec[k]==('' if expected[k] is None else str(expected[k])) for k in rec)
    mask=rendered.locator_mask(row['locator'])
    fp=read(HERE/'locate_r1/out/FOOTPRINT.json')
    assert mask.sum()==fp['native_cells']
    for y,x in (fp['mouth_native_yx'],fp['primary_head_native_yx']):
        Y,X=map(int,np.rint([y,x]))
        assert mask[Y,X]
    assert not mask[331,6357] # fixed original northern R13 mouth face, east of this branch
    product=read(HERE/'PRODUCTION_BINDING.json');f=Path(product['store'])
    release_id=product['release'];physical=None
    if (f/release_id).exists():
        receipt=read(f/release_id)
        assert product['restart'] in receipt['files']
        for k,v in receipt['files'].items():assert file_identity(f/k)==v
        override=read(f/product['restart'])
        assert override['ruling']==row['author_verbatim']
        assert set(override['supersedes']['wet_family_source_slots'])=={q['slot'] for q in fp['family_members']}
        tf=NativeTransform.from_json(data/'v3_new_world/modeling/intermediates/rf1/c1/refit_drymatched_20260918/lp/candidate_transform.json')
        y0,x0=tf.latlon(0.,0.);wh,ww=tf.world_shape
        def native_cells(q):
            lat,lon=inverse(*q.T)
            dy=(y0-lat)*wh/(2*WORLD_LAT_MAX);dx=wrap_dlon(lon-x0)*ww/360
            return np.floor(np.column_stack((dy,dx))@np.linalg.inv(tf.jacobian()).T+.5).astype(int).T
        with np.load(f/override['terrain']) as z:
            grid=np.concatenate([z['dry_grid_rc'],z['inlet_grid_rc']])
        counts=[]
        for shift in ([.5,.5],[0,0],[0,1],[1,0],[1,1]):
            y,x=native_cells(grid+shift);counts.append(int(np.count_nonzero(~mask[y,x])))
        save(out/'TILE_FOOTPRINT.json',dict(counts_outside_registered_native_footprint=counts,terrain_samples=len(grid),native_bounds=override['native_bbox']))
        assert not any(counts),counts
        physical=dict(release=release_id,identity=file_identity(f/release_id),restart=product['restart'],files=len(receipt['files']),
                      active_terrain_samples=len(grid),centres_and_four_corners_all_registered=True)
        flank_release='releases/lp-fjord-revised-795-dry-flanks-v1.json'
        if active and (f/flank_release).exists():
            flanks=read(f/flank_release)
            for k,v in flanks['files'].items():assert file_identity(f/k)==v
            path='terrain/fjords/s13/revised-795-dry-flanks-50m.npz'
            assert path in flanks['files']
            with np.load(f/path) as z:additional=z['grid_rc']
            for shift in ([.5,.5],[0,0],[0,1],[1,0],[1,1]):
                y,x=native_cells(additional+shift)
                assert np.all(mask[y,x]),'Later sidewall construction escaped its registered family footprint'
            physical['additional_795_flanks']=dict(release=flank_release,identity=file_identity(f/flank_release),
                installed_cells=len(additional),centres_and_four_corners_all_registered=True)
    save(out/'CHECK.json',dict(status='PASS',scope='active' if active else 'candidate',registry_rows=len(rows),
         registry_sha256=digest(reg),csv_sha256=digest(tab),ruling=row['author_verbatim'],whole_sheet_declaration_accepted=ok,
         geographic_gate_source=declared.record()['registry_sha256'],native_cells=int(mask.sum()),primary_head_and_bank_included=True,
         separate_northern_sill_excluded=True,current_override=physical))
def parse():
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a,_=p.parse_known_args()
    a.out.mkdir(exist_ok=True,parents=True);return a.out
if __name__=='__main__':check(parse(),False)
