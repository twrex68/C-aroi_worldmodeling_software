"""Re-measure off-grid Polnaria using the R10 fitted projection, without rebuilding terrain.
Area quadrature: azimuthal-equidistant Jacobian = sin(colatitude)/colatitude;
pixel length = R*pi/(180*px_per_degree). Constants read through existing parser.
"""
from pathlib import Path
import numpy as np
import json,sys,datetime,hashlib
PROJECT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(Path(__file__).parent))
from c1_registration_review_v1 import read_geometry
RF=PROJECT/'v3_new_world/modeling/intermediates/rf1'
fit=json.loads((RF/'polnaria_20260918_v4/fit2/polnaria_fit.json').read_text())['fitted']
with np.load(RF/'polnaria_20260918_v5/polnaria_rf1_masks.npz') as z:land=z['land']
h=np.load(RF/'heights_r7_20260918_v10/polnaria_elev_r7.npy',mmap_mode='r')
g=read_geometry(PROJECT/'v3_new_world/CEAROI_V3_CONSTANTS.md')
cx,cy=fit['center_xy'];ppd=fit['px_per_deg_colat'];outside=0;total=0;caparea=0.;area=0.;capmax=-1.
for y in range(0,land.shape[0],128):
    yy=np.arange(y,min(y+128,land.shape[0]))[:,None];xx=np.arange(land.shape[1])[None,:]
    colat=np.hypot(yy-cy,xx-cx)/ppd;la=land[y:y+128];cap=la&(colat<90-g['north'])
    jac=np.sinc(colat/180);scale=(g['radius_km']*np.pi/180/ppd)**2
    outside+=int(cap.sum());total+=int(la.sum());caparea+=float(jac[cap].sum()*scale);area+=float(jac[la].sum()*scale)
    if cap.any():capmax=max(capmax,float(h[y:y+128][cap].max()))
result={'producer':str(Path(__file__).relative_to(PROJECT)),
    'script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    'time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'projection':fit,
    'land_px':total,'off_grid_land_px':outside,'off_grid_land_pixel_pct':100*outside/total,
    'native_land_area_km2':area,'off_grid_land_area_km2':caparea,'off_grid_area_pct':100*caparea/area,
    'off_grid_current_v10_max_m':capmax,'current_v10_sheet_max_m':float(h.max()),
    'old_report_off_grid_pct':35.0}
out=PROJECT/'ChatGPT/physical_model/outputs/s5_audit_20260919_01/polar_cap_corrected_frame.json'
with out.open('x',encoding='utf-8') as f:json.dump(result,f,indent=2)
print(json.dumps(result,indent=2))
