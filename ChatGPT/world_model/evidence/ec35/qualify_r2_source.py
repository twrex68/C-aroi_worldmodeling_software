"""Test polygon transitions and trace the actual western receiver across occupied geographic ground."""
import os
from pathlib import Path
import tempfile
import numpy as np
import rasterio
from rasterio.transform import from_origin

from coast import HERE,HELD,NAME,gather,bounds,frames,coordinates,receiving_west,trace,PREC
from world_model.evidence.ec35.verify import check_area,inspect_route
from install import raw_receivers
from world_model.evidence.wa33.common import POLICY,write,dispatch
from world_model.evidence.cj30.reconcile import DEG_M
from world_model.obligations import declared
from world_model.safe_io import load_json


def inside_segment(start,end,rectangles):
    intervals=[]
    for rec in rectangles:
        t0,t1=0.,1.
        for k0,k1,a,b in (('W','E',start[0],end[0]),('S','N',start[1],end[1])):
            delta=b-a
            if abs(delta)<1.e-14:
                if a<rec[k0]-PREC or a>rec[k1]+PREC:t0,t1=1.,0.
            else:
                left,right=sorted(((rec[k0]-a)/delta,(rec[k1]-a)/delta))
                t0=max(t0,left);t1=min(t1,right)
        if t0<=t1+1.e-8:intervals.append((t0,t1))
    through=0.
    for a,b in sorted(intervals):
        if a>through+1.e-8:break
        through=max(through,b)
    return through>=1.-1.e-8


def fixture(h,w,at_north,tmp):
    f=dict(lon_w=10.,lat_n=35.,dlon_deg=.00031,dlat_deg=.00027,H=h,W=w)
    a=bounds(f);edge=a['N']-(h*.34+.13)*f['dlat_deg']
    south,north=(edge,a['N']) if at_north else (a['S'],edge)
    contacts=[dict(intersection=[a['W'],south,a['W']+.231*f['dlon_deg'],north])]
    bands=frames(f,contacts);check_area(f,bands,contacts);y,x=coordinates(bands)
    missing= [dict(bands[0]),dict(bands[1])]
    bad=next(b for b in missing if b['lon_w']==f['lon_w'])
    bad['lon_w']+=.221*f['dlon_deg']
    try:check_area(f,missing,contacts)
    except AssertionError:pass
    else:raise AssertionError('Uncovered fractional land passed the coverage audit')
    sci=(y>=south)&(y<=north);i=np.arange(h);dist=np.min(abs(i[:,None]-i[sci]),axis=1)
    cols=np.arange(w)
    ground=5.+.13*np.minimum(cols[None,:]+1.2*dist[:,None],(w-1-cols)[None,:])
    oldf=dict(f,lon_w=a['E'],W=7);old=np.tile(np.linspace(4.95,0,7),(h,1));stage=np.full_like(old,np.nan)
    stage[:,-1]=0.;old[:,-1]=np.nan
    assert np.min(ground[:,-1])>np.max(old[:,0])
    sea_path=tmp/'original.tif';lys=f['lat_n']-(i+.5)*f['dlat_deg']
    with rasterio.open(sea_path,'w',driver='GTiff',width=7,height=h,count=2,dtype='float64',transform=from_origin(a['E'],a['N'],f['dlon_deg'],f['dlat_deg'])) as ds:
        ds.write(old,1);ds.write(stage,2)
    rr=raw_receivers(np.where(np.isfinite(old),old,stage),np.isfinite(old),f['dlat_deg']*DEG_M,f['dlon_deg']*DEG_M*np.cos(np.radians(lys)))
    packet=tmp/'original.npz';np.savez(packet,receiver=rr)
    choices=[[(y[j],a['W']-.25*f['dlon_deg'],4.98,0,j)] if sci[j] else [] for j in i]
    dirs,end=trace(ground,bands,sea_path,oldf,choices)
    Y=np.broadcast_to(y[:,None],ground.shape)
    checks=inspect_route(ground,x,Y,dirs,sea_path,packet,oldf,choices)
    assert 0<checks['western_destinations']<ground.size
    cols_changed=dirs['receiver_in_join'].copy();cols_changed[1,1]=w+7+1
    try:inspect_route(ground,x,Y,dict(dirs,receiver_in_join=cols_changed),sea_path,packet,oldf,choices)
    except AssertionError:pass
    else:raise AssertionError('Faulted stored receiver was not detected')
    return dict(shape=[h,w],north_contact=at_north,coverage_omission_detected=True,stalled_receiver_detected=True,**checks)


def main(args):
    root=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=root)
    store=Path(load_json(POLICY)['destination']);records={}
    old,eastern,plans=gather(store)
    with tempfile.TemporaryDirectory(dir=args.work) as tmp:
        fixtures=[fixture(29,53,False,Path(tmp)),fixture(71,103,True,Path(tmp))]
    for tile in load_json(HELD)['held']:
        sid=tile.rsplit('-',1)[-1];plan=plans[tile];r=plan['source'];declared.require_inside('lp',r['native_bbox'],root=root)
        name=NAME+sid;mf=load_json(store/'releases'/(name+'.json'))
        ref=load_json(store/mf['summary']['report'])
        bind=load_json(store/r['construction'])
        bands=[c['frame'] for c in ref['charts']];y,x=coordinates(bands)
        opts=receiving_west(store,old,plan['contacts'],bands)[1]
        a=[bounds(f) for f in bands]+[bounds(old[c['neighbour']]['frame']) for c in plan['contacts']]
        z=[];receiver=[];term=[];external=[]
        for c in ref['charts']:
            with np.load(store/c['restart']) as p:
                z.extend(p['land_height_m']);receiver.extend(p['receiver_in_join'][:,0]);term.extend(p['terminal_in_coast'][:,0]);external=p['external_receivers']
        z=np.array(z)
        with rasterio.open(store/bind['source_terrain']) as orig:external_offset=len(z)*(z.shape[1]+orig.width)
        crossed=0
        for row,rec in enumerate(receiver):
            if rec<external_offset:continue
            code,end=external[rec-external_offset];choices=[]
            for lat,lon,height,coast,where in opts[row]:
                if coast+1!=code or where!=end:continue
                length=DEG_M*np.hypot(y[row]-lat,(x[row,0]-lon)*np.cos(np.radians((y[row]+lat)*.5)))
                choices.append(((z[row,0]-height)/length,lon,lat))
            assert choices
            _,lon,lat=max(choices)
            assert inside_segment((x[row,0],y[row]),(lon,lat),a),(sid,row,lon,lat,rec)
            crossed+=1
        seam=bands[1]['row0'];vertical=abs(np.diff(z,axis=0))
        crossing=float(np.median(vertical[seam-1]))
        sides=float(np.median(vertical[np.r_[seam-8:seam-1,seam:seam+7]]))
        records[sid]=dict(all_western_receiver_segments_fully_on_owned_ground=True,external_receivers=crossed,
                          seam_median_native_step_m=crossing,neighbour_median_native_step_m=sides,
                          relative_seam_amplitude=crossing/sides)
    write(args.out/'CHECK.json',dict(status='PASS',fixtures=fixtures,sites=records))


if __name__=='__main__':dispatch(main)
