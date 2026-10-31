"""REUSE CHECK: complete upstream support from existing E4/route-v3 kernels.
Searched installed scripts, source catalogue and the saved full-frame context.
The prior raw-context owner measures a terminal basin, too large for the pilot.
Extend that analysis with one declared internal cut; do not crop a watershed.
E4 owns metric receivers, route-v3 owns topological order/destinations, Stage F
and the native-source adapter own district/mask interpretation. This scratch
inventory is not imported by production and never changes a terrain field.
Parameters identify all inputs; no feature-specific logic or new routing code.
"""
from pathlib import Path
import argparse,contextlib,json,os,time
import numpy as np


def main():
    ap=argparse.ArgumentParser()
    for key in ('context','contract','cache','work','out'):ap.add_argument('--'+key,required=True)
    ap.add_argument('--required-district',required=True,type=int)
    ap.add_argument('--fine-step-km',required=True,type=float)
    ap.add_argument('--halo-km',type=float,default=15.)
    a=ap.parse_args();work=Path(a.work);out=Path(a.out);work.mkdir();out.mkdir()
    if not .075<=a.fine_step_km<=.25:raise ValueError('approved 75-250 m resolution interval required')
    os.environ['NUMBA_CACHE_DIR']=a.cache
    with (work/'launch.log').open('x',encoding='utf-8',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
        started=time.perf_counter()
        from numba import njit
        import cearoi_erosion_v4 as E
        import cearoi_route_v3 as R
        import cearoi_s12_sheet_geom_v1 as S
        import cearoi_provenance_v1 as PV
        import cearoi_districts_loader_v2 as D
        import l3_plains_stage_v16 as F
        import l3_source_support_v16 as N
        context=json.loads(Path(a.context).read_text(encoding='utf-8'))
        contract=json.loads(Path(a.contract).read_text(encoding='utf-8'))
        command=next(r['command'] for r in contract['stages'] if r['stage']=='stageF')
        arg=lambda flag:command[command.index(flag)+1]
        slug=arg('--slug');source=Path(arg('--glacial'))/(slug+'_glacial.npy')
        field=Path(arg('--field'))/(slug+'_uplift_field.npz');lem=Path(arg('--lem'))
        for name,digest in context['source_hashes'].items():assert PV.sha256(Path(name))==digest
        assert str(source) in context['source_hashes'] and str(field) in context['source_hashes']
        z=np.load(source,mmap_mode='r');h,w=z.shape;cy,cx=context['centre_yx'];cut=cy*w+cx
        with np.load(field) as data:seeds=data['outlets']
        geom=S.sheet_geom(slug,h,w);frame=geom.geom_grid(np.arange(h,dtype=float),np.arange(w,dtype=float))
        recv,_=E.steepest_receivers(np.asarray(z,dtype=float).ravel(),seeds.ravel(),
            *[frame[k].ravel() for k in ('gyy','gxy','gyx','gxx')],h,w,False)

        original_recv=recv.copy()
        route=np.asarray(context['downhill_path'])[:,:2].astype(int)
        route_ids=route[:,0]*w+route[:,1]
        recv[route_ids]=-1
        order,acyclic=njit(cache=False)(R.kahn_order.py_func)(recv,np.ones(z.size,bool));assert acyclic
        dest=njit(cache=False)(R.destinations.py_func)(order,recv,seeds.ravel())
        lookup=np.full(z.size,-1,np.int16);lookup[route_ids]=np.arange(len(route_ids),dtype=np.int16)
        groups=lookup[dest];inside=np.flatnonzero(groups>=0);labels=groups[inside]
        ys,xs=np.divmod(inside,w);count=len(route_ids)
        ymin=np.full(count,h,int);xmin=np.full(count,w,int);ymax=np.full(count,-1,int);xmax=ymax.copy()
        np.minimum.at(ymin,labels,ys);np.minimum.at(xmin,labels,xs)
        np.maximum.at(ymax,labels,ys);np.maximum.at(xmax,labels,xs)
        ymin=np.minimum.accumulate(ymin);xmin=np.minimum.accumulate(xmin)
        ymax=np.maximum.accumulate(ymax);xmax=np.maximum.accumulate(xmax)
        sizes=np.cumsum(np.bincount(labels,minlength=count))
        district_data=D.load_districts(slug,purpose='terrain')
        district_full=F.blocks_to_px(district_data['district'],h,w)
        foreign=np.cumsum(np.bincount(labels,weights=(district_full.ravel()[inside]!=a.required_district).astype(int),minlength=count))
        candidates=[]
        for i,(ry,rx) in enumerate(route[:-1]):
            lt,ln=map(float,geom.latlon(ry,rx));hy,hx=[int(np.ceil(a.halo_km/s))+2 for s in geom.step_at(ry,rx)]
            ya,yb,xa,xb=ymin[i]-hy,ymax[i]+hy+1,xmin[i]-hx,xmax[i]+hx+1
            if min(ya,xa)<0 or yb>h or xb>w:continue
            la,lo=geom.latlon(np.array([ya-.5,yb-.5,ya-.5,yb-.5]),np.array([xa-.5,xa-.5,xb-.5,xb-.5]))
            ns=(la-lt)*S.M.KM_PER_DEG;ew=((lo-ln+180)%360-180)*S.M.KM_PER_DEG*np.cos(np.radians(lt))
            fine_count=int(np.ceil(np.ptp(ns)/a.fine_step_km)*np.ceil(np.ptp(ew)/a.fine_step_km))
            candidates.append({'route_index':i,'native_cells':int(sizes[i]),'fine_cells':fine_count,'off_district_cells':int(foreign[i])})
        admitted=[r for r in candidates if r['fine_cells']<=3_000_000 and r['off_district_cells']==0]
        assert admitted
        selection=max(admitted,key=lambda r:(r['native_cells'],r['route_index']))
        cy,cx=map(int,route[selection['route_index']]);cut=cy*w+cx
        downstream=int(original_recv[cut]);assert downstream>=0
        basin=((groups>=0)&(groups<=selection['route_index'])).reshape(h,w)
        assert int(basin.sum())==selection['native_cells']
        # Independent equality with a single cut and the existing destination kernel.
        original_recv[cut]=-1
        order,acyclic=njit(cache=False)(R.kahn_order.py_func)(original_recv,np.ones(z.size,bool));assert acyclic
        dest=njit(cache=False)(R.destinations.py_func)(order,original_recv,seeds.ravel())
        assert np.array_equal(basin,(dest==cut).reshape(h,w))
        del groups,lookup,original_recv

        yy,xx=np.nonzero(basin)
        box=[int(yy.min()),int(yy.max())+1,int(xx.min()),int(xx.max())+1]
        lat0,lon0=map(float,geom.latlon(cy,cx));steps=geom.step_at(cy,cx)
        hy,hx=[int(np.ceil(a.halo_km/s))+2 for s in steps]
        y0,y1,x0,x1=box[0]-hy,box[1]+hy,box[2]-hx,box[3]+hx
        assert 0<=y0<y1<=h and 0<=x0<x1<=w
        sw=np.s_[y0:y1,x0:x1];patch=np.asarray(z[sw]).copy();mask=basin[sw].copy()
        with np.load(field) as data:native=N.native_downstream_field(data,sw,patch)
        domain_path=lem/(slug+'_lem_domain.npy');touched_path=source.with_name(slug+'_glacial_touched.npy')
        held=native['held']|np.load(domain_path,mmap_mode='r')[sw]|np.load(touched_path,mmap_mode='r')[sw]
        district=D.load_districts(slug,purpose='terrain')
        districts=F.blocks_to_px(district['district'],h,w)[sw]
        lat,lon=geom.latlon(np.array([y0-.5,y1-.5,y0-.5,y1-.5]),np.array([x0-.5,x0-.5,x1-.5,x1-.5]))
        north=(lat-lat0)*S.M.KM_PER_DEG
        east=((lon-lon0+180)%360-180)*S.M.KM_PER_DEG*np.cos(np.radians(lat0))
        bounds=[float(east.min()),float(north.min()),float(east.max()),float(north.max())]
        fine_shape=[int(np.ceil((bounds[3]-bounds[1])/a.fine_step_km)),int(np.ceil((bounds[2]-bounds[0])/a.fine_step_km))]
        inventory={name:{str(v):int(c) for v,c in zip(*np.unique(arr[mask],return_counts=True))}
                   for name,arr in [('source_cls',native['cls']),('district',districts),('held',held),('water',native['water'])]}
        arrays=dict(basin=mask,height=patch,held=held,water=native['water'],source_cls=native['cls'],district=districts,
                    minimum=native['minimum'],origin_yx=np.array([y0,x0]),cut_yx=np.array([cy-y0,cx-x0]))
        payload=out/'native_support.npz'
        with payload.open('xb') as f:np.savez_compressed(f,**arrays);f.flush();os.fsync(f.fileno())
        # Retain the complete original receiving path; do not reroute downstream.
        path=np.array(context['downhill_path'])[selection['route_index']:];assert list(path[0,:2])==[cy,cx]
        assert np.array_equal(z[path[:,0].astype(int),path[:,1].astype(int)],path[:,2])
        record={'status':'COMPLETE_RAW_TRIBUTARY_CANDIDATE_NOT_SHAPING_ADMISSION','cut_yx':[cy,cx],
                'downstream_receiver_yx':list(divmod(downstream,w)),'native_basin_cells':int(basin.sum()),
                'area_km2':float(frame['area_km2'][basin].sum()),'native_basin_bbox':box,
                'native_support_bbox':[y0,y1,x0,x1],'halo_km_requested':a.halo_km,
                'fine_step_km':a.fine_step_km,'fine_local_bounds_km':bounds,'fine_shape':fine_shape,'fine_cells':int(np.prod(fine_shape)),
                'within_three_million':bool(np.prod(fine_shape)<=3_000_000),'local_centre_latlon':[lat0,lon0],
                'inventory':inventory,'downstream_context':path.tolist(),'selection':selection,'candidate_sizes':candidates,
                'receiving_terminal':context['terminal_yx'],'receiving_semantics':'source class 0 ocean per Stage F CLS; unselected ocean has no selected-water feature ID',
                'source_hashes':context['source_hashes']|{str(p.resolve()):PV.sha256(p) for p in (Path(a.context),Path(a.contract),domain_path,touched_path)},
                'payload_sha256':PV.sha256(payload),'script_sha256':PV.sha256(Path(__file__)),
                'seconds':time.perf_counter()-started,
                'remaining':['choose/qualify physical process support; 15 km is comparison collar, not proof of solver support',
                    'fine boundary/source ownership, subclass banks and scientific imagery',
                    'retained downstream path is fixed native context, not a finished fine-grid downstream product']}
        with (out/'TRIBUTARY.json').open('x',encoding='utf-8') as f:json.dump(record,f,indent=2);f.flush();os.fsync(f.fileno())
        print(json.dumps({k:record[k] for k in ('native_basin_cells','area_km2','fine_shape','fine_cells','inventory','seconds')}))


if __name__=='__main__':
    try:main()
    except Exception:
        import sys,traceback
        if '--work' in sys.argv:
            log=Path(sys.argv[sys.argv.index('--work')+1])/'launch.log'
            if log.exists():
                with log.open('a',encoding='utf-8') as f:traceback.print_exc(file=f)
        raise
