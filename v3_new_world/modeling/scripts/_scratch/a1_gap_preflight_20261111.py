"""Bounded existing-bank capacity checks; no admission, placement or layouts.

REUSE CHECK: spain_metadata_capacity_20261111 supplies the native-phase WCS
readback, spain_review_jpeg_20261111 supplies dated imagery, and the saved
Uruguay capacity/exclusion masks supply the local remaining-area upper bound.
Their frozen outputs stay unchanged. This diagnostic combines those existing
checks for a concrete next-round request, without another terrain pipeline.
"""
from pathlib import Path
from urllib.parse import urlencode
import argparse, hashlib, json, time
import numpy as np
import rasterio
from PIL import Image
from scipy.ndimage import binary_erosion, label
from c1_etopo_windows_v11 import verified_windows_response

R=Path(__file__).resolve().parents[4]; B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ap=argparse.ArgumentParser(); ap.add_argument('--out',type=Path,required=True)
O=ap.parse_args().out; O.mkdir(); started=time.monotonic()
receipts=[]
def load(path,expected=None):
    digest=sha(path)
    if expected: assert digest==expected
    receipts.append(dict(path=str(path.relative_to(R)),sha256=digest,bytes=path.stat().st_size))
    return np.load(path)
def area(m): return int(m.sum())/1600
def stats(m):
    labels,n=label(m,np.ones((3,3),bool)); sizes=np.bincount(labels.ravel())[1:]/1600
    # Integral-image census, not packing or placement. The 6 km rectangle is
    # one legacy helper's context requirement, not the chosen production path.
    q=np.pad(m.astype(np.int64).cumsum(0).cumsum(1),((1,0),(1,0)))
    counts=q[240:,240:]-q[:-240,240:]-q[240:,:-240]+q[:-240,:-240]
    return dict(area_km2=area(m),components=int(n),largest_component_km2=float(sizes.max()) if n else 0,
        derivative_3x3_support_km2=area(binary_erosion(m,np.ones((3,3),bool))),
        complete_6km_context_positions=int((counts==240*240).sum()))
approval=read(B/'spain_confirmation_20261111/out/APPROVAL.json')
base=read(B/'qualification_confirmation_20261110/APPROVAL.json')
with load(Path(base['mask_path']),base['mask_sha256']) as f:
    original={k.removesuffix('_proposed'):stats(f[k]) for k in f.files if k.endswith('_proposed')}
additions={}
for row in approval['additions']:
    with load(R/row['mask_path'],row['mask_sha256']) as f: additions[row['source_id']]=stats(f[row['mask_key']])
up=B/'uruguay_final_mask_r2_20261111/out/proposal_masks.npz'
with load(up,'b0deae0d5c11520b5e86ec4fc8224dd40df34dd68090d80bf4bb677e7004e7ba') as f:
    u={k:f[k] for k in f.files}
additions['uruguay_lomadas']=stats(u['proposed_addition'])
with load(B/'district_qualification_capacity_r2_20261111/out/uruguay_lomadas_expanded.npz',
          'f7dde541d05ab473ea070f8a220951fbc3b3b500930a683cf2df7fd986211647') as f:
    extra=f['diagnostic_eligible']&~u['original_candidate']&~f['prior_anchor']
uruguay=dict(outside_original_candidate=stats(extra),fine_imagery_covered_km2=area(extra&u['image_coverage']))
cuts=['2015_other_cover_150m_or_unmapped','ponds_canals_civil_works_100m','mapped_roads_100m','urban_250m',
      'coherent_dark_1000m2_75m','fine_bright_75m','manual_concern_100m','imagery_boundary_100m']
screened=extra.copy()
for key in cuts: screened &= ~u[key]
uruguay['existing_screen_upper_bound']=stats(screened)
uruguay['not_qualified']='Prior detailed review targeted the original candidate; these extra cells need separate inspection and confirmation.'
report=dict(status='GAP_PREFLIGHT_NOT_SOURCE_ADMISSION',original_masks=original,confirmed_additions=additions,
    uruguay_remaining=uruguay,admitted_km2=7559.235,deficit_before_selection_losses_km2=214.765,
    sources=[],receipts=receipts,layouts=0,terrain_attempts=0,newly_admitted_km2=0,
    limitations=['Mask areas are kept in their own registered frames; no approximate union replaces accepted masks.',
      'Derivative/context censuses are diagnostics, not a selected usable-area estimate or new eligibility law.',
      'Wider same-centre Spanish reads are raw capacity, pending detailed imagery, exclusions and confirmation.'])
def save(): (O/'REPORT.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
save()
for old in [r for r in read(B/'spain_metadata_capacity_20261111/out/REPORT.json')['results'] if r.get('numeric_readback')]:
    name=old['id'].removesuffix('_30km'); l,b,r,t=old['requested_bounds']; bounds=[l-10000,b-10000,r+10000,t+10000]
    row=dict(id=name,old_bounds=old['requested_bounds'],bounds_utm=bounds,centre_latlon=old['centre_latlon'])
    report['sources'].append(row)
    if time.monotonic()-started>65: row['failure']='Preflight request reserve reached'; save(); continue
    params=[('service','WCS'),('version','2.0.1'),('request','GetCoverage'),('coverageId','Elevacion25830_25'),
        ('format','image/tiff'),('subset',f'x({bounds[0]},{bounds[2]})'),('subset',f'y({bounds[1]},{bounds[3]})')]
    row['dem_url']='https://servicios.idee.es/wcs-inspire/mdt?'+urlencode(params)
    try:
        with verified_windows_response(row['dem_url'],12_000_000,O/(name+'_50km'),request_seconds=18): pass
        p=O/(name+'_50km')/'response.bin'
        assert sha(R/old['path'])==old['sha256']
        with rasterio.open(p) as ds, rasterio.open(R/old['path']) as prior:
            z=ds.read(1); valid=ds.read_masks(1)>0
            assert ds.shape==(2000,2000) and ds.res==(25,25) and ds.crs.to_epsg()==25830
            assert list(ds.bounds)==bounds and np.array_equal(z[400:1600,400:1600],prior.read(1))
            outer=valid.copy(); outer[400:1600,400:1600]=False
            row.update(dem_path=str(p.relative_to(R)),dem_sha256=sha(p),bytes=p.stat().st_size,
                transform=list(ds.transform),crs=ds.crs.to_string(),old_cells_exact=1440000,
                raw_valid_km2=area(valid),new_outer_numeric_km2=area(outer),new_outer_nonpositive_km2=area(outer&(z<=0)))
    except Exception as exc: row['failure']=repr(exc)
    save()
    if 'dem_path' not in row or time.monotonic()-started>80: continue
    layer='PNOA2013' if name=='campina_cordoba' else 'PNOA2016'
    params=dict(SERVICE='WMS',VERSION='1.1.1',REQUEST='GetMap',SRS='EPSG:25830',BBOX=','.join(map(str,bounds)),
        WIDTH=2500,HEIGHT=2500,LAYERS=layer,STYLES='',FORMAT='image/jpeg')
    row['image_url']='https://www.ign.es/wms/pnoa-historico?'+urlencode(params)
    try:
        with verified_windows_response(row['image_url'],8_000_000,O/(name+'_overview'),request_seconds=18): pass
        p=O/(name+'_overview')/'response.bin'
        with Image.open(p) as im: assert im.size==(2500,2500) and im.format=='JPEG'; im.verify()
        row.update(image_path=str(p.relative_to(R)),image_sha256=sha(p),image_layer=layer,requested_image_sampling_m=20)
    except Exception as exc: row['image_failure']=repr(exc)
    save()
print(json.dumps(dict(uruguay=uruguay,sources=report['sources']),indent=2))
