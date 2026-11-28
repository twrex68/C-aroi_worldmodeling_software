"""Independently reopen both physical bands and follow every wet and dry receiver to sea level."""
import subprocess
from PIL import Image
from scipy import ndimage
from context import *
from lower import previous,reach
from checks import verify

PREFIX='LP-24-74-marked-estuary'
def relief(path,z,water,kd,ks,gap):
    z=np.where(np.isfinite(z),z,kd);wet=np.isfinite(water)|np.isfinite(ks);valid=np.isfinite(z)
    rows,cols=ndimage.distance_transform_edt(~valid,return_distances=False,return_indices=True);filled=z[rows,cols]
    sy,sx=np.gradient(filled,50.,50.);norm=np.sqrt(1+(16*sx)**2+(16*sy)**2)
    shade=np.clip(.72+(-.6*16*sx+.65*16*sy+.4)/norm*.44,0.,1.18)
    h=np.clip((z-.1)/8,0,1);blue=np.clip((np.nan_to_num(water)-z)/32,0,1)
    dry=np.stack((171+35*h,181+24*h,126+32*h),axis=2);sea=np.stack((103-46*blue,172-56*blue,177-32*blue),axis=2)
    rgb=np.where(wet[:,:,None],sea,dry)*shade[:,:,None];rgb[~valid]=[245,243,234];rgb=np.clip(rgb,0,255).astype('u1')
    i,j,h,w=gap;im=Image.fromarray(rgb);left=im.crop((j-30,i-15,j+w+26,i+h+55)).resize((int((w+56)*2),int((h+70)*2)),Image.Resampling.NEAREST)
    output=Image.new('RGB',(im.width+left.width+12,max(im.height,left.height)),(245,243,234));output.paste(im,(0,0));output.paste(left,(im.width+12,0));output.save(path)

def main(a):
    site,fr,aff,bounds=context();latest=next(reversed(sorted(HERE.glob('build_r*/out/BUILD.json'))));out=latest.parent
    rec0=load_json(latest);chart=out/(PREFIX+'.tif');packet=out/(PREFIX+'.npz');assert file_identity(chart)==rec0['chart'] and file_identity(packet)==rec0['packet']
    ext=STORE/'releases/eastern-24-74-divergent-mouth-v1.json'
    remark='workspace_reopen'
    if ext.is_file():
        rel=load_json(ext);c=rel['summary']['terrain'];p=rel['summary']['restart'];assert rel['files'][c]==rec0['chart'] and rel['files'][p]==rec0['packet']
        chart=STORE/c;packet=STORE/p;remark='installed_reopen'
        for n,ident in rel['files'].items():assert file_identity(STORE/n)==ident
    g=reach(site,aff,bounds);kd,ks,files=previous(g)
    with rasterio.open(chart) as ds,np.load(packet) as q,np.load(STORE/site['source']['blob']) as old,rasterio.open(STORE/site['source']['terrain']) as coast:
        assert ds.crs==coast.crs and ds.units==('m','m') and ds.transform==g['frame'] and ds.dtypes==('float64','float64')
        z,stage=ds.read();report,rec,end=verify(z,stage,kd,ks,ds.transform,q,old)
        i,j,h,w=q['site_box'];tile=z[i:i+h,j:j+w];wet=np.isfinite(stage[i:i+h,j:j+w])
        reserved=wet|q['bank'][i:i+h,j:j+w]
        a.work.mkdir(parents=True,exist_ok=True);np.savez_compressed(a.work/'plain-check.npz',actual=tile,exclude=reserved)
        save(a.work/'frame.json',rec0['registered']['frame']);root=Path(os.environ['CEAROI_ROOT'])
        command=subprocess.run([str(root/'ChatGPT/world_model/.venv/Scripts/python.exe'),'-B',str(HERE/'referee.py'),str(a.work)],capture_output=True,text=True)
        if command.returncode:raise ValueError(command.stderr[-3000:])
        classes=load_json(a.work/'plain-check.json');assert not classes['failures'],classes
        route=np.isfinite(z)
        d=a.out/'native-drainage.npz';np.savez_compressed(d,index=np.flatnonzero(route),receiver=rec[route],sea_destination=end[route],shape=z.shape)
        if remark=='installed_reopen':
            with np.load(STORE/rel['summary']['drainage']) as oldpath,np.load(d) as new:
                assert all(np.array_equal(oldpath[key],val) for key,val in new.items())
        relief(a.out/'native-relief.png',z,stage,kd,ks,q['site_box'])
    proof=load_json(EV/'wa33/readback_r1/out/CHECK.json')
    cargo=STORE/'restart/inland/cargo-round-trip-verified-v1.json';assert file_identity(cargo)['sha256']==proof['cargo_control']['sha256']
    cargo_actual=load_json(cargo);assert cargo_actual['independently_checked_stations']==proof['cargo_control']['stations'] and cargo_actual['two_ship_clear_width_m']==proof['cargo_control']['two_ship_clear_width_m'] and cargo_actual['route_min_depth_m']==proof['cargo_control']['route_min_depth_m']
    save(a.out/'CHECK.json',dict(status='PASS',verification=remark,chart=file_identity(chart),drainage=file_identity(d),source_coast=file_identity(STORE/site['source']['terrain']),
        native=report,checked_class=classes,other_ne_river_reused_source=proof['release_sha256'],separate_four_lake_cargo=proof['cargo_control'],fresh_station_levels_derived_from=OUTLETS,
        prior_coast_overlap=0,registry=declared.record()['registry_sha256']))
if __name__=='__main__':dispatch(main)
