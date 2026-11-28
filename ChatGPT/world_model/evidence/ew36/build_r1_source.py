"""Construct the authored final reach and complete the outstanding 24/74 eastern plain parcel."""
import subprocess
from PIL import Image
from context import *
from lower import geometry
from surface import render

def main(a):
    site,fr,af,bounds=context();g,kd,ks,_,occ=geometry(site,fr,af,bounds);root=Path(os.environ['CEAROI_ROOT'])
    a.work.mkdir(parents=True,exist_ok=True);save(a.work/'site.json',site)
    run=subprocess.run([str(root/'ChatGPT/world_model/.venv/Scripts/python.exe'),'-B',str(HERE/'plain.py'),str(a.work)],capture_output=True,text=True)
    if run.returncode:raise ValueError(run.stderr[-3500:])
    ordinary=np.load(a.work/'ordinary.npy')
    with np.load(a.work/'region.npz') as q:z,water,r=render(g,q,ordinary,kd,ks)
    gg=g['frame'];prefix='LP-24-74-marked-estuary';packet=a.out/(prefix+'.npz');chart=a.out/(prefix+'.tif')
    src=STORE/site['source']['terrain']
    with rasterio.open(src) as orig:
        profile=orig.profile
    profile.update(dtype='float64',count=2,nodata=float('nan'),height=z.shape[0],width=z.shape[1],transform=gg,compress='DEFLATE',predictor=3,tiled=True,blockxsize=128,blockysize=128,BIGTIFF='IF_SAFER')
    with rasterio.open(chart,'w',**profile) as ds:
        for k,(band,val) in enumerate([('Terrain or bed elevation',z),('Water surface',water)],1):
            ds.write(val,k);ds.set_band_description(k,band);ds.set_band_unit(k,'m')
        ds.update_tags(vertical_datum='Cearoi mean sea level',river='Northeastern lake, second authored outlet',source='D-112, D-115 and D-116')
    np.savez_compressed(packet,site_box=np.array([*g['gap'],*ordinary.shape]),bank=r['bank'],marine=r['sea'],centerline_local_xy_m=r['line'],original_local_xy_m=r['original_xy'],signed_chainage_to_mouth_m=r['s'],signed_stages_m=r['station_stage'],geo=np.array([af.c,af.f,g['mx'],g['my']]),native_bbox=np.array([2318,7115,2344,7145]))
    # Preserve the actual shoreline for review, with the original west-of-coast parcel outlined.
    dr=r['dry'];wet=r['wet'];u=r['sea'];i,j=g['gap'];h,w=ordinary.shape
    rgb=np.full((*z.shape,3),[241,239,224],np.uint8);rgb[np.isfinite(kd)]=[193,181,153];rgb[np.isfinite(ks)]=[78,147,173]
    rgb[dr]=[158,176,128];rgb[r['bank']]=[178,158,116];rgb[wet]=[73,137,172];rgb[u]=[49,102,142];rgb[i:i+h,j+w-1]=[97,101,67]
    Image.fromarray(rgb).save(a.out/'native-coverage.png')
    save(a.out/'BUILD.json',dict(status='CONSTRUCTED',chart=file_identity(chart),packet=file_identity(packet),lower_guide=occ,registered=load_json(a.work/'plain.json'),registry=declared.record()['registry_sha256'],dry=int(dr.sum()),wet=int(wet.sum()),bank=int(r['bank'].sum()),wet_in_parcel=int((wet&r['extent']).sum()),water_lift_m=r['max_wet_lift_m'],land_lift_m=r['max_dry_lift_m'],source=file_identity(src),fixed_marine_native=[2336,7136],external_river_control=OUTLETS))
if __name__=='__main__':dispatch(main)
