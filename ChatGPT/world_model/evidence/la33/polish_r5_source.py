"""Independent native-lighting readback on actual registered parcels, with the reviewed crop and adjacent faces."""
import argparse,os,tempfile,traceback
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
from world_model.obligations import declared
from world_model.safe_io import load_json
from world_model.lp_plain_catchment import raw_receivers
from world_model.evidence.la33.location import HERE,EV,WHOLE,POLICY,write
from world_model.evidence.la33.alluvium import west,meridional
import cearoi_metric_v1 as planet

def shade(z,dy,dx):
    gx=np.gradient(z,axis=1)/dx[:,None];gy=np.gradient(z,axis=0)/dy
    intensity=(.579228*gx*15.-.579228*gy*15.+.573576)/np.sqrt(1.+(15*gx)**2+(15*gy)**2)
    light=1.+2.3*(intensity-.573576)
    return np.clip(light[:,:,None]*np.array([173,175,147]),0,255).astype('uint8')

def main(out):
    data=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',WHOLE,root=data)
    store=Path(load_json(POLICY)['destination'])
    west_sites={r['id']:r for r in load_json(HERE/'survey_r1/out/CONTACTS.json')['contacts']}
    north_sites={r['id']:r for r in load_json(EV/'ln33/survey_r1/out/CONTACTS.json')['contacts']}
    old=load_json(store/'releases/plain-interior-la33-011.json')
    tiles=load_json(store/old['summary']['catalog']);ids=[v['id'] for v in old['summary']['outcomes'] if v['status']=='VERIFIED']
    pairs=[]
    for a in west_sites.values():
        for b in west_sites.values():
            ay,ax,cy,cx=a['owner'];by,bx,dy,dx=b['owner']
            if cy!=by or a['sub']!=b['sub'] or min(cx,dx)-max(ax,bx)<5:continue
            pairs.append((min(cx,dx)-max(ax,bx),a['id'],b['id']))
    _,pa,pb=max(pairs)
    meridional_old=load_json(store/'releases/plain-interior-ln33-001.json')
    targets=list(dict.fromkeys(ids+[pa,pb]+[r['id'] for r in meridional_old['summary']['outcomes'] if r['status']=='VERIFIED']))
    results=[];images={};levels={};bands=[]
    for name in targets:
        site=(west_sites|north_sites)[name];p=site['source'];s=site['coast'];side=site.get('shore','W')
        declared.require_inside('lp',site['owner'],root=data)
        with np.load(store/p['receiver_and_restart']) as o,np.load(store/s['receiver_and_restart']) as c:
            old=o['land_height_m'];coast=np.where(np.isfinite(c['land_height_m']),c['land_height_m'],c['water_surface_m'])
            stage=c['water_surface_m'];cr=c['receiver'];pr=o['receiver_in_join']
            lat=o['latitude'];clat=c['latitude'];edge=old[:,-1] if side=='W' else old[-1 if side=='N' else 0]
        try:
            if side=='W':
                z,f,form,metrics,dy,dx=west(site,edge,lat,p['frame'])
                full=np.column_stack((coast,old,z));wet=np.zeros_like(full,bool);wet[:,:coast.shape[1]]=np.isfinite(stage)
                width=full.shape[1];nw=coast.shape[1]+old.shape[1]
                rec=raw_receivers(full,~wet,dy,dx)
                def resize(r,w):return np.where(r>=0,(r//w)*width+r%w,-1)
                assert np.array_equal(rec[:,:coast.shape[1]],resize(cr,coast.shape[1]))
                assert np.array_equal(rec[:,coast.shape[1]:nw],resize(pr,nw))
            else:
                z,f,nlat,form,metrics,dy,dx=meridional(site,edge,p['frame']);north=side=='N'
                full=np.vstack((coast,old,z) if north else (z,old,coast))
                lats=np.r_[clat,lat,nlat] if north else np.r_[nlat,lat,clat]
                wet=np.zeros_like(full,bool);start=0 if north else len(z)+len(old)
                wet[start:start+len(coast)]=np.isfinite(stage)
                width=full.shape[1];offset=0 if north else len(z)*width
                rec=raw_receivers(full,~wet,dy,f['dlon_deg']*planet.KM_PER_DEG*1000*np.cos(np.radians(lats)))
                assert np.array_equal(rec[start:start+len(coast)],np.where(cr>=0,cr+start*width,-1))
                ss=len(coast) if north else len(z)
                assert np.array_equal(rec[ss:ss+len(old)],pr+offset)
            inds=np.arange(full.size).reshape(full.shape)
            target=np.where(wet,inds,rec).ravel()
            assert (target>=0).all()
            for _ in range(target.size.bit_length()):target=target[target]
            assert wet.ravel()[target].all()
            image=shade(z,dy,dx);w=z.shape[1];crop=min(600,w-2);x=(w-crop)//2
            if name in ids:
                row=next(t for t in tiles if t['tile'].endswith(name))
                historical=load_json(store/row['construction'])
                gy,gx=np.gradient(z-gaussian_filter(z,6.))
                amplitude=np.sqrt(np.mean((gx*gx+gy*gy)[12:-12],axis=0))
                for panel in historical['panels'][:-1]:
                    c=panel['last']-1
                    if 34<=c<w-34:
                        far=.5*(np.mean(amplitude[c-32:c-16])+np.mean(amplitude[c+17:c+33]))
                        bands.append(dict(id=name,column=c,ratio=float(np.mean(amplitude[c-3:c+4])/far)))
            block=site['block'].replace('/','-')
            key='plain-'+block
            if key not in images:
                Image.fromarray(image[:,x:x+crop]).save(out/(key+'.png'));images[key]=True
            if name in (pa,pb):levels[name]=(z,dy,dx,site['owner'],site['sub'])
            result=dict(id=name,side=side,block=site['block'],status='PASS',shape=list(z.shape),registered_measures=metrics,form=form)
        except Exception as exc:
            result=dict(id=name,side=side,status='HELD',reason=repr(exc),trace=traceback.format_exc())
        results.append(result);write(out/'POLISH.json',dict(results=results,adjacent_pair=[pa,pb]))
    if pa in levels and pb in levels:
        za,dy,dxa,a,sub=levels[pa];zb,_,dxb,b,_=levels[pb]
        left=max(a[1],b[1]);right=min(a[3],b[3]);sx=sub[1]
        aa=za[:,(left-a[1])*sx:(right-a[1])*sx];bb=zb[:,(left-b[1])*sx:(right-b[1])*sx]
        together=np.vstack((aa,bb));slope=np.hypot(*np.gradient(together));rows=aa.shape[0]
        ratio=float(np.median(slope[rows-2:rows+2])/np.median(slope[rows-19:rows+19]))
        Image.fromarray(shade(together,dy,np.r_[dxa,dxb])).save(out/'ADJACENT.png')
        step=np.abs(aa[-1]-bb[0]);top=np.argsort(step)[-12:]
        join=dict(amplitude_ratio=ratio,overlap_samples=len(aa[0]),maximum_step=float(step.max()),
                worst=[dict(i=int(i),step_m=float(step[i]),north_m=float(aa[-1,i]),south_m=float(bb[0,i])) for i in top],
                p50_p90_p99_m=np.percentile(step,[50,90,99]).tolist())
    else:join=None
    ok=all(r['status']=='PASS' for r in results) and join and join['maximum_step']<.8 and .65<join['amplitude_ratio']<1.48 and len(bands)==14 and all(.65<b['ratio']<1.48 for b in bands)
    write(out/'POLISH.json',dict(status='PASS' if ok else 'HELD',results=results,adjacent_pair=[pa,pb],join=join,bands=bands))

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);a,_=ap.parse_known_args();a.out.mkdir(exist_ok=True,parents=True)
    try:main(a.out)
    except Exception:
        (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
