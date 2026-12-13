"""Install checked terrain and drainage behind the previously retained coastal mouths."""
import argparse
from collections import Counter, defaultdict
import json
import os
from pathlib import Path
import sys
import tempfile
import traceback

import numpy as np
import rasterio
from world_model.lp_production_store import publish
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'st28'))
from more import geotiff, BANDS
from publish import POLICY


def write(path, doc):
    path.write_text(json.dumps(doc, indent=2, allow_nan=False)+'\n',encoding='utf-8')


def run(work,out):
    work.mkdir(exist_ok=True,parents=True)
    root=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=root)
    checks=sorted(HERE.glob('readback_r*/out/VERIFIED.json'),key=lambda p:int(p.parents[1].name.split('_r')[-1]))
    ready=load_json(checks[-1])
    policy=load_json(POLICY)
    store=Path(policy['destination'])
    docs=defaultdict(list)
    for row in ready['tiles']:
        docs[row['run']].append(row)
    receipts=[]
    for cohort,rows in sorted(docs.items()):
        suffix=cohort.split('_r')[-1]
        batch='coastal-plain-inland-ns-'+suffix.zfill(3)
        with tempfile.TemporaryDirectory(dir=work) as tmp:
            tmp=Path(tmp)
            files={}
            products=[]
            amounts=Counter()
            areas=Counter()
            for name,row in enumerate(rows):
                key=row['tile']
                source=HERE/cohort/'out'/key
                record=source/'BUILD.json'
                b=load_json(record)
                declared.require_inside('lp',b['owner_box'],root=root)
                assert file_identity(record)==row['build']
                zfile=source/'INLAND.npz'
                assert file_identity(zfile)==row['packet']==b['packet']
                block=b['block']
                blockdir=block.replace('/','-')
                label=b['id']
                directory=f'restart/{blockdir}/{label}/'
                rname=directory+'terrain-and-drainage.npz'
                tname=f'terrain/{blockdir}/{label}-50m.tif'
                vname=directory+'geographic-check.json'
                bname=directory+'construction.json'
                tif=tmp/f'{name}.tif'
                geo=tmp/f'{name}.json'
                write(geo,row)
                geotiff(tif,zfile,dict(id=label,block=block,district=b['district'],frame=b['frame']))
                files.update({tname:(tif,file_identity(tif)),rname:(zfile,row['packet']),
                              vname:(geo,file_identity(geo)),bname:(record,row['build'])})
                src=b['source']
                product=dict(tile=label,block=block,district=b['district'],terrain=tname,receiver_and_restart=rname,
                    native_bbox=b['owner_box'],frame=b['frame'],source_tile=src['tile'],source_receiver=src['receiver_and_restart'],
                    source_terrain=src['terrain'],source_release='releases/'+src['release'],receiver_coordinate_basis=b['joined_frame'],
                    geographic_check=vname,construction=bname,dry_samples=b['new_dry_samples'],dry_area_km2=b['area_km2'],marine_stage_samples=0)
                products.append(product)
                amounts[block]+=product['dry_samples']
                areas[block]+=product['dry_area_km2']
            cat='restart/coastal-batches/'+batch+'.json'
            catfile=tmp/'catalog.json'
            write(catfile,products)
            files[cat]=catfile,file_identity(catfile)
            summary=dict(verified_tiles=len(products),catalog=cat,dry_samples=sum(amounts.values()),
                dry_area_km2=sum(areas.values()),dry_samples_by_block=amounts,dry_area_by_block_km2=areas,
                marine_samples=0,joined_coastal_face_samples=sum(v['interface_samples'] for v in rows),
                source_receivers_preserved=sum(v['exact_retained_receiver_samples'] for v in rows),
                shoreline='Each inland tile drains to an existing north- or south-facing coast at fixed 0 m stage.')
            sourcefiles=[HERE/(cohort+'_source.py'),HERE/'landward.py',HERE/'drain.py',HERE/'verify_tile.py',
                HERE/'parallel_readback.py',HERE/(checks[-1].parents[1].name+'_source.py'),HERE.parent/'cj30/route_grade.py',HERE/'survey.py',HERE/'release.py',HERE.parent/'dl29/terrain.py',HERE.parent/'dl29/residual.py',
                HERE.parent.parent/'district_carver.py',HERE.parents[3]/'v3_new_world/modeling/scripts/l3_plains_stage_v153.py']
            summary['producer_sha256']={src.relative_to(HERE.parents[3]).as_posix():file_identity(src)['sha256'] for src in sourcefiles}
            summary['construction_registry_sha256']=b['registration_sha256']
            summary['active_registry_sha256']=declared.record()['registry_sha256']
            receipt=publish(store,batch,files,summary,policy,work)
            manifest=store/receipt['manifest']
            assert file_identity(manifest)['sha256']==receipt['sha256']
            for rel,ident in load_json(manifest)['files'].items():
                assert file_identity(store/rel)==ident
            for item in products:
                with rasterio.open(store/item['terrain']) as ds,rasterio.open(store/item['source_terrain']) as coast, np.load(store/item['receiver_and_restart']) as z, np.load(store/item['source_receiver']) as o:
                    assert ds.units==('m','m') and ds.descriptions==BANDS
                    assert all(np.array_equal(ds.read(i),z[k],equal_nan=True) for i,k in enumerate(BANDS,1))
                    assert ds.bounds.right-coast.bounds.right<2e-12
                    north=ds.bounds.top<=coast.bounds.top
                    source_edge=o['land_height_m'][-1 if north else 0]
                    assert np.array_equal(source_edge,z['inherited_edge_m'])
                    np.testing.assert_allclose([coast.bounds.left,coast.bounds.right],[ds.bounds.left,ds.bounds.right],rtol=0,atol=2e-12)
                    np.testing.assert_allclose(coast.bounds.bottom if north else coast.bounds.top,
                        ds.bounds.top if north else ds.bounds.bottom,rtol=0,atol=2e-12)
                    old=np.where(np.isfinite(o['land_height_m']),o['land_height_m'],o['water_surface_m'])
                    added=z['land_height_m']
                    heights=np.vstack([old,added] if north else [added,old])
                    assert (heights.ravel()[z['receiver_in_join']]<z['land_height_m']).all()
                    assert np.all(o['water_surface_m'].ravel()[z['marine_destination_in_coast']]==0)
            receipts.append(dict(batch=batch,receipt=receipt,summary=summary))
            write(out/'PUBLISHED.json',dict(verified=len(receipts)==len(docs),batches=receipts))
    assert sum(r['summary']['dry_samples'] for r in receipts)==ready['new_samples']


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    for k in ('work','out'):
        parser.add_argument('--'+k,type=Path,required=True)
    args,_=parser.parse_known_args()
    args.out.mkdir(exist_ok=True,parents=True)
    try:
        run(args.work,args.out)
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise

