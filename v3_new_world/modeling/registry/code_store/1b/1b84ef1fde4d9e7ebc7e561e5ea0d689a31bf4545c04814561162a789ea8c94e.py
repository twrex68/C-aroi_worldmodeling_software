"""Read existing pilot plates and LP class membership; write small review evidence."""
import json
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT/'ChatGPT/physical_model/outputs/reference_detail_review_20260920_01'
PILOT = ROOT/'v3_new_world/modeling/intermediates/rf1/erosion_lp_pilot_20260920_v1'
GEN = ROOT/'v3_new_world/modeling/intermediates/rf1/heights_v13_20260920_v3'
plates=[]
for stem in ['lp_pilot_overview','lp_pilot_closeups','lp_pilot_1to1_texture']:
    with Image.open(PILOT/(stem+'.png')) as im:
        size=im.size
        im=im.convert('RGB')
        im.thumbnail((2200,1800))
        target=OUT/(stem+'_review.jpg')
        if target.exists(): raise FileExistsError(target)
        im.save(target,quality=93)
        plates.append(dict(source=stem+'.png',source_size=size,proxy_size=im.size))
        if stem=='lp_pilot_1to1_texture':
            # Preserve the first plate rows at original image sampling for inspection.
            with Image.open(PILOT/(stem+'.png')) as original:
                crop=original.crop((0,0,min(original.width,2100),min(original.height,1400)))
                crop.convert('RGB').save(OUT/'lp_pilot_texture_native_plate_crop.jpg',quality=95)

with np.load(GEN/'lp_elev_v13_aux.npz',allow_pickle=False) as aux:
    treat=aux['treat']
    # Ocean/exterior IDs match the pilot's explicit outlet classification.
    rowcounts=np.count_nonzero((treat!=0)&(treat!=1),axis=1)
    H,W=treat.shape
report=json.loads((GEN/'lp_elev_v13.json').read_text(encoding='utf-8'))
probe=json.loads((OUT/'engine_review_probes_v1.json').read_text(encoding='utf-8'))
la0=81.64451043376789; lay=-0.01224271357854434
# Values quoted from the hashed LP report's exact latitude coefficients.
lat=la0+lay*np.arange(H)
amid=probe['lp_geometry']['pilot_scalar_area_km2']
lmid=probe['lp_geometry']['latitude_deg'][1]
areas=amid*np.cos(np.radians(lat))/np.cos(np.radians(lmid))
ratio=amid/areas
valid=rowcounts>0
order=np.argsort(ratio[valid])
rat=ratio[valid][order]; weights=rowcounts[valid][order]
cum=np.cumsum(weights)/weights.sum()
quant={str(p):float(rat[min(np.searchsorted(cum,p),len(rat)-1)]) for p in [.05,.5,.95]}
result=dict(plates=plates,land_geometry=dict(
    land_cells=int(rowcounts.sum()),latitude_min=float(lat[valid].min()),
    latitude_max=float(lat[valid].max()),
    scalar_area_divided_by_local_area_land_cell_weighted_quantiles=quant,
    land_area_using_pilot_scalar_km2=float(rowcounts.sum()*amid),
    land_area_using_local_metric_km2=float((rowcounts*areas).sum()),
    note='Unweighted cell quantiles, explicit treat != 0,1; diagnostic of driver input, not a rerun of erosion'))
with (OUT/'pilot_asset_review_v1.json').open('x',encoding='utf-8') as f:
    json.dump(result,f,indent=2)
print(json.dumps(result,indent=2))
