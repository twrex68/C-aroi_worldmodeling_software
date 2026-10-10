"""Bounded feasibility bounds for the selected lake and surrounding-plain levels."""
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
import survey_carrand_relief_v1 as survey
import inventory_carrand_v4 as inv
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json
PROFILE=PKG/'profiles/carrand_land_fit_v1.json'

def worker(report):
    cfg=load_json(PROFILE)
    for k,v in cfg['inputs'].items():
        if file_identity(ROOT/v['path'])['sha256']!=v['sha256']:raise ValueError('Input '+k)
    p=lambda k:ROOT/cfg['inputs'][k]['path']
    selection=load_json(p('selection'));bbox=cfg['bbox_y0_y1_x0_x1']
    with np.load(p('mask'),allow_pickle=False) as a:mask=a['water_feature_id']
    with np.load(p('crop'),allow_pickle=False) as a:land=a['land_final'];cls=a['cls']
    z=survey.read_crop(p('terrain'),bbox);dry=(land>0)&~np.isin(cls,(0,1,2,3))&(mask==0)
    raised=np.zeros(mask.shape,bool);rr=np.load(p('raise_mask'),allow_pickle=False)
    y0,y1,x0,x1=bbox;raised[1150-y0:3424-y0,:]=rr[:,x0-2088:x1-2088];del rr
    output=[];rings=np.zeros(mask.shape,np.uint8)
    for code,name in enumerate(('carrand','wuran','osul','saral'),1):
        body=mask==code;ring=ndi.binary_dilation(body,np.ones((3,3),bool),iterations=12)&dry;plain=ring&(cls==12)
        shore=ndi.binary_dilation(body,np.ones((3,3),bool))&dry
        L=selection['lakes'][name]['design_surface_m'];target=L+35
        v=z[plain].astype(np.float64);floored=np.maximum(v,L+2)
        soft=L+2+.5*((v-L-2)+np.hypot(v-L-2,10.))
        output.append({'lake':name,'target_lake_m':L,'target_plain_mean_m':target,'plain_cells':int(plain.sum()),
            'minimum_raise_only_all_ring_above_water_mean_m':float(floored.mean()),
            'soft_floor_10m_mean_m':float(soft.mean()),'plain_above_target_cells':int((v>target).sum()),
            'baseline_maximum_plain_m':float(v.max()),'shore_cells':int(shore.sum()),'shore_outside_raise_cells':int((shore&~raised).sum()),
            'plain_outside_raise_cells':int((plain&~raised).sum()),'ring_overlap_cells':int((plain&(rings>0)).sum()),
            'plain_lowest_shore_m':float(z[shore&(cls==12)].min()),'baseline_maximum_nonplain_shore_m':float(z[shore&(cls!=12)].max()) if (shore&(cls!=12)).any() else None})
        rings[plain]=code
    write_new_json(report,{'passed':True,'lakes':output,'scope':'Necessary mean/shore feasibility bounds only; no new terrain or fitted recipe.'})

if __name__=='__main__':raise SystemExit(bounded.run(__file__,PROFILE,worker,extra_sources=(Path(survey.__file__),Path(inv.__file__))))
