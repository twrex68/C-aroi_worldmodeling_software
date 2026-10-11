"""Exhaustive accepted lake/island centres and real upstream support diagnosis."""
from pathlib import Path
import ast
import numpy as np
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
from carrand_saral_terrain_reader_v13 import SaralSystemTerrain
from carrand_saral_terrain_reader_v11 import SaralSystemTerrain as PriorTerrain
PROFILE=PKG/'profiles/carrand_estuary_coverage_v2.json'


def worker(report):
    p=load_json(PROFILE)
    for r in p['inputs'].values():assert file_identity(ROOT/r['path'])['sha256']==r['sha256']
    assert load_json(ROOT/p['inputs']['full_grid_check']['path'])['passed']
    model=SaralSystemTerrain(ROOT/p['inputs']['manifest']['path']);falls=model.base.falls
    checks={};lake_rows=[];island_rows=[]
    for rec,keys,depths in model.base.lakes:
        exact=True;not_claimed=True;count=0
        for start in range(0,len(keys),2048):
            k=keys[start:start+2048];y=k//rec['shape'][1]+rec['origin_native_yx'][0];x=k%rec['shape'][1]+rec['origin_native_yx'][1]
            before=PriorTerrain.sample_native(model,y,x);after=model.sample_native(y,x)
            for name in before:exact&=np.array_equal(before[name],after[name],equal_nan=True)
            not_claimed&=not after['estuary_applied'].any() and not after['falls_edge_extended'].any();count+=len(k)
        checks[rec.get('lake',str(rec['code']))+'_all_native_centres_preserved']=bool(exact and not_claimed)
        lake_rows.append(dict(code=rec['code'],samples=count,unchanged=bool(exact),estuary_excluded=bool(not_claimed)))
    for number,row in enumerate(falls.record['tiles'],1):
        ident=row['id'];kind=falls.data[ident+'_kind'];iy,ix=np.nonzero(kind==2)
        held=falls.data[ident+'_solid_m'][iy,ix];exact=True;not_claimed=True
        for start in range(0,len(iy),2048):
            yy=iy[start:start+2048];xx=ix[start:start+2048];step=row['grid_step_km']
            e=row['grid_origin_en_km'][0]+(xx+.5)*step;n=row['grid_origin_en_km'][1]+(yy+.5)*step
            y,x=falls._native(e,n);after=model.sample_native(y,x)
            exact&=np.all(after['kind']==2) and np.all(after['feature_id']==100+number) and np.array_equal(after['solid_m'],held[start:start+2048])
            not_claimed&=not after['estuary_applied'].any() and not after['falls_edge_extended'].any() and np.isnan(after['water_m']).all()
        checks[ident+'_all_fine_land_centres_preserved']=bool(exact and not_claimed)
        island_rows.append(dict(id=ident,samples=len(iy),step_km=row['grid_step_km'],unchanged=bool(exact),estuary_excluded=bool(not_claimed)))
    # Native and fine source support around the five original high-water sampling gaps (fixed by the separately verified edge reader).
    a=model.estuary.data;ee,nn=np.meshgrid(a['east_km'],a['north_km']);m=a['unsupported_water'];e=ee[m];n=nn[m];y,x=falls._native(e,n)
    origin=falls.levels['native_origin_yx'];i=np.rint(y).astype(int)-origin[0];j=np.rint(x).astype(int)-origin[1]
    fo,fs=falls.base['fine_origin_native_yx'],falls.base['fine_step_native_yx'];fi=np.rint((y-fo[0])/fs[0]).astype(int);fj=np.rint((x-fo[1])/fs[1]).astype(int)
    clean=lambda v:float(v) if np.isfinite(v) else None
    rows=[];arrays={}
    for k in range(len(e)):
        local=dict(east_km=float(e[k]),north_km=float(n[k]),native_yx=[float(y[k]),float(x[k])],native_cell_yx=[int(np.rint(y[k])),int(np.rint(x[k]))],native_water_m=clean(falls.levels['water_surface_m'][i[k],j[k]]),native_middle_depth_m=clean(falls.depths['middle_depth_m'][i[k],j[k]]),native_original_wet=bool(falls.original_wet[i[k],j[k]]))
        inside=0<=fi[k]<falls.base['wet'].shape[0] and 0<=fj[k]<falls.base['wet'].shape[1]
        local['inside_fine_grid']=bool(inside)
        if inside:
            local['fine_wet']=bool(falls.base['wet'][fi[k],fj[k]])
            local['fine_water_m']=clean(falls.base['water_surface_m'][fi[k],fj[k]])
            local['fine_bed_m']=clean(falls.base['bed_elevation_m'][fi[k],fj[k]])
        ys=slice(i[k]-3,i[k]+4);xs=slice(j[k]-3,j[k]+4)
        for name,source in [('water',falls.levels['water_surface_m']),('depth',falls.depths['middle_depth_m']),('wet',falls.original_wet)]:arrays[f'point{k}_{name}']=source[ys,xs]
        rows.append(local)
    save=report.parent/'CARRAND_UPSTREAM_EDGE_CONTEXT_v1.npz'
    with save.open('xb') as f:np.savez_compressed(f,**arrays)
    write_new_json(report,dict(passed=all(checks.values()),checks=checks,inputs=p['inputs'],lakes=lake_rows,islands=island_rows,total_lake_centres=sum(z['samples'] for z in lake_rows),total_island_land_centres=sum(z['samples'] for z in island_rows),upstream_edge_context=rows,payload=dict(path=save.relative_to(ROOT).as_posix(),**file_identity(save)),scope='Every accepted native named-lake centre and every 25/50 m island land-cell centre is queried through the actual combined reader. This does not establish unsampled subcell coastal continuity or complete mainland terrain.'))


if __name__=='__main__':
    local=Path(__file__).parent;seen=set();queue=[Path(__file__)]
    while queue:
        source=queue.pop()
        for node in ast.walk(ast.parse(source.read_text(encoding='utf-8'))):
            names=[node.module] if isinstance(node,ast.ImportFrom) and node.module else [a.name for a in node.names] if isinstance(node,ast.Import) else []
            for name in names:
                child=local/(name.split('.')[0]+'.py')
                if child.exists() and child not in seen:seen.add(child);queue.append(child)
    raise SystemExit(run(__file__,PROFILE,worker,extra_sources=tuple(sorted(seen))))
