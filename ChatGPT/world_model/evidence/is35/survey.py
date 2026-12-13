"""Read island contracts, ownership, native geography and the rules at each candidate coast."""
import csv
import os
from pathlib import Path

import numpy as np
from scipy import ndimage

from world_model.evidence.wa33.common import POLICY, dispatch, write
from world_model.lp_district_window import INPUTS
from world_model.lp_terrain_bindings import checked_sha
from world_model.obligations import declared
from world_model.obligations.registry_lib import Registry
from world_model.safe_io import file_identity, load_json

HERE = Path(__file__).resolve().parent
EV = HERE.parent
RF = 'v3_new_world/modeling/intermediates/rf1/'
INV = RF+'island_inventory_20261001_v3/inventory.json'
C35 = RF+'uplift_field_20261029_bed_completion_c35_lp/lp_uplift_field.npz'
CAT = 'restart/whole-LP/catalog-9db11b41cf5f/BUILD.json'


def main(args):
    root = Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=root)
    store = Path(load_json(POLICY)['destination'])
    prior = load_json(store/CAT)
    with (store/prior['land_coverage_table']).open(encoding='utf-8',newline='') as stream:
        occupied = {row['block'] for row in csv.DictReader(stream) if int(row['distinct_50m_dry_samples'])}
    for name in ('eastern_plain_coastal_joins','north_divergent_arm','ruled_hills','northeast_river_banks'):
        extra=prior['production_readbacks'][name]
        for key in ('physical_blocks','dry_samples_by_block','by_block_dry'):
            occupied.update(extra.get(key,{}))
    river = load_json(EV/'nr34/maskcheck_r1/out/CHECK.json')
    occupied.update(river['physical_blocks'])
    fields=load_json(EV/'io28/bind_r1/out/INDEX.json')
    checked_sha(root/INV,fields['source_sha256'][INV])
    path,digest=INPUTS['partition']
    checked_sha(root/path,digest)
    with np.load(root/path,allow_pickle=False) as data:
        classes=data['cls'];lake=data['lake_id']
    ocean,number=ndimage.label(np.isin(classes,[0,1]) & (lake==0))
    ocean_code=1+np.argmax(np.bincount(ocean.ravel())[1:])
    land=~np.isin(classes,[0,1,2,3]) & (lake==0)
    labels,_=ndimage.label(land,np.ones((3,3),bool))
    reg=Registry(str(root))
    allowed=[];skipped=[]
    info=[q for q in load_json(root/INV)['islands'] if q['sheet']=='lp' and q['eligible']
          and not q['authored_exception'] and q['lat']<55 and q['gazetteer_id']
          and not (q['range_px'] or q['lone_px'] or q['hill_px']) and 100<=q['area_km2']<=12000]
    for q in info:
        y,x,z,w=q['bbox_yxyx']
        if not (y>3 and x>3 and z<classes.shape[0]-3 and w<classes.shape[1]-3):
            skipped.append([q['gazetteer_id'],'sheet edge']);continue
        box=[y-3,x-3,z+3,w+3]
        declared.require_inside('lp',box,root=root)
        rulings=reg.check({'sheet':'lp','bbox':box})
        sl=np.s_[box[0]:box[2],box[1]:box[3]]
        dry=labels[sl]==q['body']
        yy,xx=np.nonzero(dry)
        if not len(yy) or len(yy)!=q['px']:
            skipped.append([q['gazetteer_id'],'different current footprint']);continue
        blocks={f'{i}/{j}' for i,j in zip((yy+box[0])//96,(xx+box[1])//96)}
        reasons=[]
        if blocks&occupied: reasons.append('existing terrain in geographic block')
        if np.any(classes[sl][dry]!=12):reasons.append('other geology')
        if not np.all((ocean[sl]==ocean_code)|dry):reasons.append('another shore or inland water')
        if reasons:
            skipped.append([q['gazetteer_id'],reasons]);continue
        label=q['gazetteer_id']
        np.savez_compressed(args.out/(label+'.npz'),dry=dry,box=box,classes=classes[sl])
        allowed.append(dict(island=q,box=box,blocks=sorted(blocks),lookup=[s['obligation_id'] for s in rulings['hits']],
                            dispatch=fields['islands'].get(str(q['body'])),native_mask=file_identity(args.out/(label+'.npz'))))
    with np.load(root/C35,allow_pickle=False) as source:
        for key in ['upl_type','upl_group','upl_mean','upl_peak','region_id','canyon_trunk','glacial','fjord_intensity']:
            field=source[key]
            for site in allowed:
                q=site['island'];a,b,c,d=site['box']
                mask=labels[a:c,b:d]==q['body'];values=field[a:c,b:d][mask]
                result=np.unique(values).tolist() if key in ('upl_type','upl_group','region_id','canyon_trunk','glacial') else np.percentile(values.astype(float),[0,50,100]).tolist()
                site.setdefault('regional_fields',{})[key]=result
                if key in ('upl_mean','upl_peak','upl_type','upl_group'):
                    np.save(args.out/(q['gazetteer_id']+'-'+key+'.npy'),field[a:c,b:d])
            del field
    write(args.out/'SITES.json',dict(status='MEASURED',candidates=allowed,skipped=skipped,registry=declared.record()['registry_sha256'],
         existing_catalog=CAT,inventory=file_identity(root/INV),native_partition=file_identity(root/path),regional_source=file_identity(root/C35)))


if __name__=='__main__':
    dispatch(main)
