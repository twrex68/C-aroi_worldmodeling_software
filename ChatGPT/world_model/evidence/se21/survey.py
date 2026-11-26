"""Compare original artwork at its registered pixel scale and identify derivative products."""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
import cearoi_sheet_geom_v2 as sheets
import cearoi_metric_v1 as planet
import cearoi_world_stitch_lib_v1 as tile

D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'nj21'))
from join import ROOT,output,read,save

REF=ROOT/'Review/Cearoi reference images'
RF=ROOT/'v3_new_world/modeling/intermediates/rf1'
FIT=RF/'c1/refit_drymatched_20260918/lp'
ART=REF/'Lishan and Palantine V2 flat hill extent.png'


def main(out):
    # Larger local drawings are inventoried by header only. Decode pixels only on the registered grid below.
    Image.MAX_IMAGE_PIXELS=200_000_000
    geo=sheets.sheet_geom('lp')
    ref=json.loads(read(FIT/'report.json')['extraction_meta'])
    assert tile.sha256(ART)==ref['source_sha256']
    art_shape=read(FIT/'candidate_transform.json')['source_shape']
    donor=np.array([6614,5912])
    receiver=np.array([6615,5911])
    corner=(donor+receiver)/2
    lat,lon=geo.latlon(*corner)
    step=np.array(geo.nt.step_km(lat))*1000
    step_m=float(planet.gc_km(*geo.latlon(*donor),*geo.latlon(*receiver))*1000)
    # The older expanded maps and the newer Ruthar sheets get explicit inventories.
    # Coincident image dimensions alone are insufficient for transferring coordinates.
    pictures=Path.home()/'Pictures/Cëaroi'
    files=set(REF.glob('Lishan*.png'))|set((ROOT/'maps').glob('*.*g'))|set((ROOT/'wiki articles/_reference').glob('*lishan*.?*g'))
    files.update((pictures/'Claude output').rglob('Lishan*.*g'))
    files.update((ROOT/'Review/overlays and ai output/S12_island_contract_v18').glob('*corprey*.png'))
    files.add(REF/'Cëaroi New World Map flat oceans and seas.png')
    with Image.open(ART) as im:
        refpatch=np.array(im.crop((5895,6598,5930,6632)).convert('RGB')).astype(int)
    inventory=[]
    traces={}
    for p in sorted(files):
        with Image.open(p) as im:
            row=dict(path=str(p),size=list(im.size),sha256=tile.sha256(p))
            if list(im.size[::-1])==art_shape:
                rgb=np.array(im.crop((5895,6598,5930,6632)).convert('RGB')).astype(int)
                refwet=refpatch[:,:,2]-refpatch[:,:,0]>15
                wet=rgb[:,:,2]-rgb[:,:,0]>15
                row.update(patch_pixels=int(wet.size),patch_role_agreement=float(np.mean(refwet==wet)),
                           patch_rgb_agreement=float(np.mean((rgb==refpatch).all(axis=2))))
                if p==ART or p==REF/'Lishan and Palantine V2 flat no grid.png':
                    vals=[]
                    for i in range(-4,6):
                        y,x=donor+i*(receiver-donor)
                        vals.append(dict(yx=[int(y),int(x)],along_m=(i-.5)*step_m,
                                         rgb=rgb[y-6598,x-5895].tolist(),wet=bool(wet[y-6598,x-5895])))
                    traces[p.name]=vals
            inventory.append(row)
    save(out/'SOURCES.json',dict(registered_art=str(ART),source_shape=art_shape,source_sha256=ref['source_sha256'],
         pixel_steps_m=step.tolist(),final_step_m=step_m,files=inventory,traces=traces,
         transform_sha256=tile.sha256(FIT/'candidate_transform.json')))

if __name__=='__main__':
    main(output())
