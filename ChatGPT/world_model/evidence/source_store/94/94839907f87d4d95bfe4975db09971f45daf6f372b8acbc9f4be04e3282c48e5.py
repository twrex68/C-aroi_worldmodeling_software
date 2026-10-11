"""Disambiguate original protected contacts from current accepted water."""
from pathlib import Path
import numpy as np
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
from adopt_saral_feature_cuts_v2 import read,arrays
import inspect_carrand_source_support_v1 as crops
from carrand_saral_terrain_reader_v11 import SaralSystemTerrain
PROFILE=PKG/'profiles/carrand_link_contacts_v1.json'
def worker(report):
    p=load_json(PROFILE)
    for r in p['inputs'].values():assert file_identity(ROOT/r['path'])['sha256']==r['sha256']
    survey=read(p['inputs']['survey']);rows=[r for r in survey['links'] if r['conservative_protected_solid_cells']>0];boxes=[r['bbox'] for r in rows]
    aux=crops.member_crops(ROOT/p['inputs']['aux']['path'],'protect',boxes);classes=crops.member_crops(ROOT/p['inputs']['partition']['path'],'cls',boxes);lake=crops.member_crops(ROOT/p['inputs']['partition']['path'],'lake_id',boxes)
    t=SaralSystemTerrain(ROOT/p['inputs']['terrain']['path']);out=[]
    for r,b,aa,cc,ll in zip(rows,boxes,aux,classes,lake):
        q=np.array(r['possible_contact_native_yx']);y,x=q.T;iy=y-b[0];ix=x-b[2];v=t.sample_native(y,x)
        cells=[dict(native_yx=[int(a),int(b)],original_cls=int(c),aux_protect=int(k),legacy_lake_id=int(l),current_kind=int(kind),current_feature_id=int(fid),current_water_m=float(lev) if np.isfinite(lev) else None) for a,b,c,k,l,kind,fid,lev in zip(y,x,cc[iy,ix],aa[iy,ix],ll[iy,ix],v['kind'],v['feature_id'],v['water_m'])]
        out.append(dict(id=r['id'],parent=r['parent'],bbox=r['bbox'],cells=cells,still_dry_cells=int((v['kind']==0).sum()),now_water_cells=int((v['kind']==1).sum()),now_island_cells=int((v['kind']==2).sum())))
    rec=dict(passed=True,links=out,scope='Original protected native contacts classified against actual accepted current water/island reader. No protection waiver, generated reroute or terrain change.')
    write_new_json(report.parent/'CARRAND_LINK_CONTACTS_v1.json',rec);write_new_json(report,rec)
if __name__=='__main__':raise SystemExit(run(__file__,PROFILE,worker,extra_sources=(Path(crops.__file__),)))
