"""Install a ready-to-open relief GeoTIFF for each reviewed island and reconcile its signed mask."""
import csv
import hashlib
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import rasterio
from rasterio.enums import ColorInterp
from world_model.evidence.wa33.common import POLICY,dispatch,write
from world_model.lp_production_store import publish
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json

HERE=Path(__file__).resolve().parent
R=10512070.

def install(args,selection,check,readback_identity):
    root=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=root)
    policy=load_json(POLICY);store=Path(policy['destination'])
    assert selection['reviewed']
    sites={r['island']:r for r in check['sites']}
    assert check['registry']==declared.record()['registry_sha256']
    boxes={r['island']['gazetteer_id']:r['box'] for r in load_json(HERE/'survey_r2/out/SITES.json')['candidates']}
    archive=load_json(store/'restart/whole-LP/catalog-9db11b41cf5f/BUILD.json')
    with (store/archive['land_coverage_table']).open(encoding='utf-8',newline='') as f:
        old={r['block']:int(r['distinct_50m_dry_samples']) for r in csv.DictReader(f)}
    east=load_json(HERE.parent/'rg35/ownership_r1/out/OWNERSHIP.json')
    existing=set(east['dry_samples_by_block'])|set(east['northern_arm'])
    used=[];rows=[]
    for code in selection['reviewed']:
        row=sites[code];box=boxes[code]
        declared.require_inside('lp',box,root=root)
        assert row['status']=='PHYSICAL_PASS' and not row['holds']
        assert not (existing&row['by_block'].keys()) and not any(old[b] for b in row['by_block'])
        for a,b,c,d in used:assert max(a,box[0])>=min(c,box[2]) or max(b,box[1])>=min(d,box[3])
        used.append(box)
        receipt=store/'releases'/row['manifest']
        assert file_identity(receipt)==row['identity']
        refs=load_json(receipt)['files']
        assert all(file_identity(store/n)==refs[n] for n in (row['terrain'],row['drainage']))
        with TemporaryDirectory(dir=args.work) as t:
            work=Path(t);file=work/'relief.tif'
            with rasterio.open(store/row['terrain']) as ds:
                z,stage=ds.read();meta=ds.profile.copy();aff=ds.transform;crs=ds.crs
            dry=np.isfinite(z);sea=np.isfinite(stage)
            step=R*np.deg2rad(-aff.e)
            widths=R*np.deg2rad(aff.a)*np.cos(np.deg2rad(aff.f+(np.arange(len(z))+.5)*aff.e))
            field=np.where(dry,z,0.);ey,ex=np.gradient(field);ey/=step;ex/=widths[:,None]
            illum=np.clip((.66-.51*ex+.55*ey)/np.sqrt(1+ex**2+ey**2),.1,1.)
            f=np.clip(field/max(np.percentile(z[dry],95),1.),0.,1.)
            meta.update(count=4,dtype='uint8',compress='deflate',predictor=2,photometric='RGB');meta.pop('nodata',None)
            with rasterio.open(file,'w',**meta) as dst:
                dst.colorinterp=(ColorInterp.red,ColorInterp.green,ColorInterp.blue,ColorInterp.alpha)
                dst.update_tags(island=code,source_terrain=row['terrain'],elevation_units='metres',renderer='Local bed gradient at geographic cell width. Marine apron at zero.')
                for ix,(bot,top,water) in enumerate(zip([142,158,113],[201,186,154],[76,133,153],strict=True),1):
                    color=np.clip((bot+(top-bot)*f)*(.44+.86*illum),0,255).astype('uint8')
                    color[~dry]=0;color[sea]=water;dst.write(color,ix)
                dst.write(((dry|sea)*255).astype('uint8'),4)
            with rasterio.open(file) as ds:
                assert ds.transform==aff and ds.crs==crs and np.array_equal(ds.read(4)>0,dry|sea)
                assert ds.colorinterp[-1]==ColorInterp.alpha
            name='/'.join(row['terrain'].split('/')[:-1])+'/shaded-ground-50m.tif'
            tag=hashlib.sha256(json.dumps([row['identity'],file_identity(file)],sort_keys=True).encode()).hexdigest()[:12]
            pub=publish(store,'island-shaded-relief-'+code.lower()+'-'+tag,{name:(file,file_identity(file))},dict(island=code,terrain=row['terrain'],relief=name),policy,work)
            rows.append(dict(row,shade=name,shade_release=pub['manifest'],native_box=box))
    tag=hashlib.sha256(json.dumps([rows,readback_identity],sort_keys=True).encode()).hexdigest()[:12]
    index='restart/islands/qualified-'+tag+'.json'
    report=dict(status='PASS',variant=check['variant'],registry=check['registry'],selected=rows,index=index,
        dry_samples=sum(r['samples'] for r in rows),dry_km2=sum(r['km2'] for r in rows),
        physically_tested=len(sites),references=dict(numerical=selection['readback'],visual=selection['reviewed']),
        scope='Measured plateau, shore and drainage. Each selected chart was inspected in its native view. Only D-126 FV32 has author visual acceptance.')
    with TemporaryDirectory(dir=args.work) as t:
        work=Path(t);path=work/'islands.json';write(path,report)
        p=publish(store,'plateau-island-index-'+tag,{index:(path,file_identity(path))},dict(index=index,islands=len(rows)),policy,work)
    write(args.out/'ISLANDS.json',dict(report,release=p))

def main(args):
    selection=load_json(HERE/'SELECTED.json');path=HERE/selection['readback']
    install(args,selection,load_json(path),file_identity(path))

if __name__=='__main__':dispatch(main)
