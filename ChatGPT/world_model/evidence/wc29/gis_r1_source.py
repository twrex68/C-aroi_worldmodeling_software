"""Install full-footprint replacement GeoTIFFs and a canonical two-band VRT with removed cells masked."""
import argparse
from collections import Counter
import json
import os
from pathlib import Path
import sys
import traceback
from xml.etree import ElementTree as ET
import numpy as np
import rasterio
from rasterio.windows import Window
from world_model.safe_io import file_identity,load_json
from world_model.obligations import declared
from world_model.lp_production_store import publish
HERE=Path(__file__).resolve().parent;E=HERE.parent
sys.path.insert(0,str(E/'ft29'))
import export as original
KEY='63dad9d9932539'
PREFIX='terrain/fjords/s13/atlas-'+KEY
VRT=PREFIX+'/Fjords-50m-F4-F5-v1.vrt'
BASE=PREFIX+'/Fjords-50m.vrt'
INDEX='restart/fjords/s13/f4-f5-canonical-wet-v1.json'
CTRL='restart/fjords/s13/f4-f5-989-1192-crossover-v1.json'
PROFILE='drainage/fjords/s13/f4-f5-canonical-profiles-v1.npz'
RELEASE='lp-fjord-f4-f5-canonical-wet-v1'
def save(path,obj):path.write_text(json.dumps(obj,indent=2,allow_nan=False)+'\n',encoding='utf8')
def summary_totals(store,fixes):
    total={k:np.zeros(n,dtype=ty) for k,n,ty in [('role_counts',7,'int64'),('role_area_km2',7,'float64'),('plate_counts',6,'int64')]}
    after={k:v.copy() for k,v in total.items()};diff=Counter();checked=0
    for path in sorted((store/'releases').glob('fjord-atlas-'+KEY+'-*.json')):
        source=load_json(path)['summary'];key=tuple(source['region'])
        old=dict(role_counts=source['role_counts'],role_area_km2=source['role_area_km2'],plate_counts=source['plate_samples'])
        checked+=1
        new=fixes[key]['new'] if key in fixes else old
        if key in fixes:assert fixes[key]['old']==old
        for k,v in total.items():v+=np.asarray(old[k]);after[k]+=np.asarray(new[k])
    for r in fixes.values():
        diff.update({k:v for k,v in r['difference'].items() if type(v) is int})
    return dict(regions_in_full_atlas=checked,old={k:v.tolist() for k,v in total.items()},new={k:v.tolist() for k,v in after.items()},
       difference={k:(after[k]-v).tolist() for k,v in total.items()},cell_change_totals=dict(diff))
def main(a):
    base=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=base)
    policy=load_json(E/'rg28/EXTERNAL_RETENTION.json');store=Path(policy['destination'])
    report=load_json(HERE/'build_r1/out/REGIONS.json')
    baseline=load_json(store/f'releases/fjords-gis-mosaic-{KEY}.json')
    assert file_identity(store/BASE)==baseline['files'][BASE]
    doc=ET.parse(store/BASE)
    fixes={tuple(r['region']):dict(r) for r in report['regions']}
    for key,row in fixes.items():
        tag=row['tag'];old=store/row['previous_tile'];new=store/row['replacement_tile']
        assert file_identity(old)==row['previous_identity'] and file_identity(new)==row['replacement_identity']
        tess=a.work/(tag+'.tif');target=row['replacement_geotiff'];rid='fjord-canonical-f4-f5-gis-v1-'+tag
        path=store/'releases'/(rid+'.json')
        if not path.exists():
            num=original.convert(new,tess,key)
            assert num==row['new']['role_counts'][1]
            publish(store,rid,{target:(tess,file_identity(tess))},dict(region=list(key),canonical_npz=row['replacement_tile'],samples=num),policy,a.work)
            tess.unlink()
        rc=load_json(path);row['replacement_geotiff_identity']=rc['files'][target]
        assert row['replacement_geotiff_identity']==file_identity(store/target)
        offset=row['previous_geotiff'];row['previous_geotiff_identity']=file_identity(store/offset) if offset else None
    gt=list(map(float,doc.getroot().findtext('GeoTransform').split(',')))
    r0=int(round(-gt[3]/(original.S*50)));c0=int(round(gt[0]/(original.S*50)))
    original_paths=[];changed_refs=0
    for band in doc.getroot().findall('VRTRasterBand'):
        present=set();num=int(band.get('band'))
        for src in band.findall('SimpleSource'):
            fname=src.find('SourceFilename');previous=fname.text;rect=src.find('DstRect')
            key=(r0+int(rect.get('yOff'))//original.S,c0+int(rect.get('xOff'))//original.S);present.add(key)
            if key in fixes:
                v=fixes[key];assert previous=='geotiff/'+v['tag']+'.tif'
                fname.text=Path(v['replacement_geotiff']).relative_to(PREFIX).as_posix();changed_refs+=1
            elif num==1:original_paths.append(previous)
        for key,v in fixes.items():
            if key in present:continue
            assert v['old']['role_counts'][1]==0
            s=ET.SubElement(band,'SimpleSource')
            ET.SubElement(s,'SourceFilename',relativeToVRT='1').text=Path(v['replacement_geotiff']).relative_to(PREFIX).as_posix()
            ET.SubElement(s,'SourceBand').text=str(num)
            ET.SubElement(s,'SrcRect',xOff='0',yOff='0',xSize=str(original.S),ySize=str(original.S))
            ET.SubElement(s,'DstRect',xOff=str((key[1]-c0)*original.S),yOff=str((key[0]-r0)*original.S),xSize=str(original.S),ySize=str(original.S))
            changed_refs+=1
    assert changed_refs==2*len(fixes)
    out=a.work/'canonical.vrt';doc.write(out,encoding='utf-8',xml_declaration=True)
    result=dict(schema='lp-f4-f5-canonical-wet-v1',status='PASS',original_atlas=KEY,original_vrt=BASE,original_vrt_identity=file_identity(store/BASE),
        canonical_vrt=VRT,canonical_vrt_identity=file_identity(out),raster_convention='Two bands: physical bed then water stage, both in metres relative to fixed sea level. Complete 4096-square region sources replace their old counterparts; all nodata holes in a revised region remain nodata.',
        immutable_source_profiles='drainage/fjords/s13/carve-profiles-v1.npz',authority=CTRL,authority_identity=file_identity(store/CTRL),
        canonical_changed_profiles=PROFILE,canonical_changed_profiles_identity=file_identity(store/PROFILE),
        source_attribution='Use 56 canonical F4 profile slots from the packed table in place of their original entries. Omit the 109 duplicated controls named there, including the 11 F5 red traces and 98 generated branches exclusively descended from those copied traces. Other original and generated profiles keep their IDs.',
        regions=list(fixes.values()),network=summary_totals(store,fixes),unchanged_geotiff_sources=len(original_paths),
        registry_sha256=declared.record()['registry_sha256'])
    assert result['network']['regions_in_full_atlas']==baseline['summary']['regions']
    index=a.work/'index.json';save(index,result)
    ret=publish(store,RELEASE,{INDEX:(index,file_identity(index)),VRT:(out,file_identity(out))},dict(index=INDEX,canonical_vrt=VRT,regions=len(fixes),wet_cells=result['network']['new']['role_counts'][1]),policy,a.work)
    with rasterio.open(store/VRT) as vrt,rasterio.open(store/BASE) as base_vrt:
        assert vrt.transform==base_vrt.transform and vrt.crs==base_vrt.crs and vrt.count==2 and vrt.shape==base_vrt.shape and vrt.nodata==base_vrt.nodata
        for key,r in fixes.items():
            with rasterio.open(store/r['replacement_geotiff']) as t:
                for by in range(8):
                    for bx in range(8):
                        a0=Window(bx*512,by*512,512,512);b0=Window((key[1]-c0)*4096+bx*512,(key[0]-r0)*4096+by*512,512,512)
                        np.testing.assert_array_equal(vrt.read(window=b0),t.read(window=a0))
    save(a.out/'GIS.json',dict(status='PASS',index=INDEX,canonical_vrt=VRT,release=ret['manifest'],sha256=ret['sha256'],network=result['network'],
        replaced_regions=len(fixes),whole_replacement_tiff_and_vrt_pixels_tested=len(fixes)*4096**2,unchanged_source_refs=len(original_paths)))
def parse():
    p=argparse.ArgumentParser()
    for k in ('out','work','root'):p.add_argument('--'+k,type=Path,required=True)
    a=p.parse_args();a.out.mkdir(exist_ok=True,parents=True);a.work.mkdir(exist_ok=True,parents=True);return a
if __name__=='__main__':
    a=parse()
    try:main(a)
    except Exception:(a.out/'FAILURE.txt').write_text(traceback.format_exc());raise
