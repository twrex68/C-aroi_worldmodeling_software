"""Read the original coloured strokes and trace existing v5 routes around the three open organic-centre gaps."""
import argparse
from collections import defaultdict
import gzip,json,os,re,sys,traceback
from importlib.util import module_from_spec,spec_from_file_location
from pathlib import Path
import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree
from cearoi_native_geom_v1 import NativeTransform
from world_model.lp_fjord_terrain import project,inverse
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json

HERE=Path(__file__).resolve().parent;E=HERE.parent
sys.path.insert(0,str(E/'fd29'))
from inlet import atlas,save,SOURCE
from crosswalk import identify
SLOTS=[779,5827,21354];TERRAIN='terrain/fjords/s13/exposed-thalwegs-50m-v5.npz'
def load_ink(base,store):
    idx=load_json(store/'restart/fjords/s13/network.json')
    metadata={}
    for j,ch in enumerate(idx['chunks']):
        first=ch['first'];last=idx['chunks'][j+1]['first'] if j+1<len(idx['chunks']) else 118580
        needed=[i for i in SLOTS if first<=i<last]
        if needed:
            with gzip.open(store/f'drainage/fjords/s13/chunks/{first:06d}/attributes.json.gz','rt',encoding='utf8') as stream:rows=json.load(stream)
            for i in needed:metadata[i]=rows[i-first]
    spec=spec_from_file_location('source_fjord_ink',E/'fb28/plan.py');art=module_from_spec(spec);spec.loader.exec_module(art)
    source_refs=load_json(E/'fb28/plan_r5/out/SOURCE.json')['per_plate']
    reg=load_json(store/'restart/fjords/s13/plate-registration.json');info={}
    for name in sorted({identify(r)[0] for r in metadata.values()}):
        pane=next(r for r in reg if r['id']==name);b=pane['native_bbox'];base_xy=np.array([b['y0'],b['x0']])
        f=store/'restart/fjords/s13/plates';plain=f/(name+'-pristine.png');paint=f/(name+'-marked.png')
        ext=base/art.ARCH/'extractions'/(name+'_extracted.json')
        refs=source_refs[name]
        for fn,k in [(paint,'marked'),(plain,'pristine'),(ext,'extraction')]:assert file_identity(fn)==refs[k]
        red,orange=art.pixel_masks(plain,paint,b,2);vec=load_json(ext,max_bytes=90*1024**2)
        for ci,col in enumerate(('red','orange')):
            needed=[i for i in SLOTS if identify(metadata[i])[:2]==(name,col)]
            if not needed:continue
            image=(red,orange)[ci];stencil=np.ones((3,3),bool)
            # Use the same closing as the signed extraction solely to identify its component.
            # The masks below still contain only pixels actually drawn by the author.
            labels,_=ndimage.label(ndimage.binary_closing(image,structure=stencil,iterations=[2,3][ci]),stencil)
            crops=ndimage.find_objects(labels)
            for i in needed:
                _,_,cid,k=identify(metadata[i]);comp=next(r for r in vec[col]['components'] if r['component_id']==cid)
                rawline=comp['branches'][k-1]['poly_native'] if k else comp['main_poly_native']
                clip=crops[cid-1];component=labels[clip]==cid
                assert int(component.sum())==comp['size_px']
                yy,xx=np.where(component&image[clip])
                yr=yy+clip[0].start;xr=xx+clip[1].start
                box=(int(yr.min()),int(xr.min()),int(yr.max()+1),int(xr.max()+1))
                info[i]=(dict(feature_index=i,id=metadata[i]['id'],plate=name,colour=col,component=cid,subpath=k,
                        source_text=metadata[i]['provenance'],marked_pixel_count=len(yy),marked_source=refs['marked'],source_extraction=refs['extraction']),
                    np.asarray(rawline,float),base_xy,np.column_stack((yr,xr)),box)
    return info
def togrid(tf,pts):
    r,c,scale=project(*tf.latlon(*pts.T));return np.column_stack((r,c)),scale
def project_to(q,line,chain):
    q=np.atleast_2d(q);a=line[:-1];vec=np.diff(line,axis=0);len2=np.sum(vec**2,axis=1)
    delta=q[:,None,:]-a;frac=np.clip(np.sum(delta*vec,axis=2)/np.maximum(len2,1.e-14),0,1)
    mag=np.linalg.norm(delta-frac[:,:,None]*vec,axis=2)
    j=np.arange(len(q));i=mag.argmin(axis=1)
    return chain[i]+frac[j,i]*(chain[i+1]-chain[i]),mag[j,i]
def run(out):
    base=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=base)
    store=Path('F:/LP-terrain');tf=NativeTransform.from_json(base/atlas.FRAME);plate=load_ink(base,store)
    receipt=load_json(store/'releases/lp-fjord-exposed-thalwegs-v5.json');assert file_identity(store/TERRAIN)==receipt['files'][TERRAIN]
    with np.load(store/SOURCE) as pf:
        p={k:pf[k] for k in ('feature_id','feature_offsets','chainage_m','native_yx','width_m','floor_m','stage_m','parent_index','root_index','source_start_m','source_length_m','grade_m_per_km','source_role','parent_station_m')}
    with np.load(store/TERRAIN) as z:
        v={k:z[k] for k in ('grid_rc','height_m','feature','source_root','dry_receiver_index','unconnected_grid_rc','unconnected_source_feature','is_original_center_sample')}
    egrid=v['grid_rc']+.5;root=v['source_root'];pred=v['dry_receiver_index'];records=[];trace=[]
    for i in SLOTS:
        meta,raw,native0,ink,box=plate[i]
        a,b=p['feature_offsets'][i:i+2];arc=p['chainage_m'][a:b];native=p['native_yx'][a:b];line,sc=togrid(tf,native);scl=float(np.mean(sc))
        target=v['unconnected_grid_rc'][v['unconnected_source_feature']==i]+.5
        s,dist=project_to(target,line,arc);ix=np.argsort(s);s=s[ix];target=target[ix]
        rawgrid,_=togrid(tf,raw);rawarc=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(rawgrid,axis=0),axis=1))*50/scl]
        paint_native=native0+ink/2.;paint,_=togrid(tf,paint_native)
        fy,fx=tf.latlon(*native0);dy=tf.latlon(*(native0+[1,0]))[0]-fy;dx=tf.latlon(*(native0+[0,1]))[1]-fx
        def brush(pos):
            lat,lon=inverse(*pos.T);panel=np.rint(2*np.column_stack(((lat-fy)/dy,(lon-fx)/dx))).astype(int)
            keys=panel[:,0].astype(np.int64)*2**24+panel[:,1]
            keys2=ink[:,0].astype(np.int64)*2**24+ink[:,1]
            return np.isin(keys,keys2),panel
        raw_s,raw_dist=project_to(target,rawgrid,rawarc)
        direct,pixel=brush(target);pd=cKDTree(paint).query(target)[0]*50/scl
        slots=np.flatnonzero((root==p['root_index'][i])&np.all((egrid>=line.min(axis=0)-100)&(egrid<=line.max(axis=0)+100),axis=1))
        st,dev=project_to(egrid[slots],line,arc)
        w=np.interp(st,arc,p['width_m'][a:b])*.5-100
        eligible=dev*50/scl<=w+.1;slots=slots[eligible];st=st[eligible];dev=dev[eligible]*50/scl
        by={int(slot):j for j,slot in enumerate(slots)};tree=cKDTree(egrid[slots]);dall,near=tree.query(target)
        group=np.flatnonzero(v['feature'][slots]==i)
        own_near=cKDTree(egrid[slots[group]]).query(target)[0]*50/scl if len(group) else []
        if not len(target):continue
        # Mark physically disjoint intervals along the course, then find a real draining path that
        # spans each interval within this arm's original allowed floor corridor.
        spans=np.split(np.arange(len(s)),np.where(np.diff(s)>125)[0]+1)
        nn=[]
        for chunk in spans:
            low=s[chunk].min();high=s[chunk].max()
            ups=np.where((st>=high-36)&(st<=high+250)&(dev<=np.interp(st,arc,p['width_m'][a:b])*.5-100))[0]
            best=None
            for k in ups:
                path=[k]
                while st[path[-1]]>low+36 or len(path)==1:
                    y=int(pred[slots[path[-1]]]);nx=by.get(y)
                    if nx is None or len(path)>len(chunk)*15+120:break
                    path.append(nx)
                if st[path[-1]]>low+36:continue
                path=np.array(path);rc=egrid[slots[path]]
                cover=cKDTree(rc).query(target[chunk])[0]*50/scl
                score=(float(cover.max()),float(dev[path].max()))
                if best is None or score<best[0]:best=(score,path)
            witness=None
            if best is not None:
                path=best[1];actual=egrid[slots[path]];inside_ink,_=brush(actual);_,away=project_to(actual,rawgrid,rawarc)
                witness=dict(maximum_missing_centre_to_existing_route_m=best[0][0],maximum_signed_axis_offset_m=best[0][1],route_cells=len(path),
                    same_feature_cells=int(np.sum(v['feature'][slots[path]]==i)),foreign_source_slots=np.unique(v['feature'][slots[path]][v['feature'][slots[path]]!=i]).tolist(),
                    shore_datum_m=float(p['stage_m'][i]),heights_m=[float(v['height_m'][slots[path[0]]]),float(v['height_m'][slots[path[-1]]])],
                    earliest_latest_source_station_m=[float(st[path[-1]]),float(st[path[0]])],all_cells_inside_same_original_painted_component=bool(inside_ink.all()),
                    worst_distance_to_raw_skeleton_m=float(away.max()*50/scl),route_global_rc=(actual-.5).astype(int).tolist())
            nn.append(dict(requested=len(chunk),stations_m=[float(low),float(high)],distance_from_drawn_end_m=float(arc[-1]-high),
                existing_complete_route=witness))
        raw_ends_to_compile=np.array([[np.linalg.norm(rawgrid[edge]-line[idx])*50/scl for edge in (0,-1)] for idx in (0,-1)])
        parent=int(p['parent_index'][i]);pi=np.flatnonzero(v['feature']==parent)
        parent_surface=None
        if len(pi):
            fkdist,choice=cKDTree(egrid[pi]).query(line[0],k=min(5,len(pi)))
            parent_surface=[dict(global_rc=v['grid_rc'][pi[k]].tolist(),distance_to_mathematical_fork_m=float(d*50/scl),
                       dry_parent_z_m=float(v['height_m'][pi[k]]),delta_from_nominal_mathematical_fork_m=float(v['height_m'][pi[k]]-p['floor_m'][a]))
                       for d,k in zip(np.atleast_1d(fkdist),np.atleast_1d(choice))]
        report=dict(**meta,parent=str(p['feature_id'][parent]),root=str(p['feature_id'][p['root_index'][i]]),
            five_closest_saved_cells_on_actual_parent=parent_surface,
            source_start_m=float(p['source_start_m'][i]),source_end_m=float(arc[-1]),raw_skeleton_vertices=len(raw),compiled_vertices=len(native),
            source_absolute_fork_m=float(p['floor_m'][a]),source_absolute_head_m=float(p['floor_m'][b-1]),source_datum_m=float(p['stage_m'][i]),
            source_model_grade_m_per_km=float(p['grade_m_per_km'][i]),original_paint_pixel_ground_size_m=(1000*np.array(tf.step_km(tf.latlon(*native.mean(axis=0))[0]))/2).tolist(),
            compiled_mouth_head_to_raw_either_end_m=raw_ends_to_compile.tolist(),missing_cells=len(target),literal_painted_pixels_occupied=int(direct.sum()),
            unique_original_paint_positions=len(np.unique(pixel,axis=0)),current_to_nearest_coloured_pixel_center_m=[float(pd.min()),float(pd.max())],
            missing_to_original_source_skeleton_m=[float(raw_dist.min()*50/scl),float(raw_dist.max()*50/scl)],
            missing_to_nearest_f5_certified_same_feature_m=[float(np.min(own_near)),float(np.max(own_near))] if len(group) else None,spans=nn)
        records.append(report)
        for j,q in enumerate(target):trace.append(dict(slot=i,grid_rc=(q-.5).astype(int).tolist(),chainage_m=float(s[j]),direct_ink=bool(direct[j]),
           panel_rc=pixel[j].tolist(),nearest_v5_slot=int(v['feature'][slots[near[j]]]),nearest_v5_m=float(dall[j]*50/scl),
           nearest_v5_height_m=float(v['height_m'][slots[near[j]]]),signed_candidate_bed_m=float(np.interp(s[j],arc,p['floor_m'][a:b]))))
    save(out/'WITNESS.json',dict(schema='upper-ink-and-v5-witness-v1',source_cells=len(trace),three_drawn_arms=records,per_cell=trace))
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);a,_=ap.parse_known_args();a.out.mkdir(exist_ok=True,parents=True)
    try:run(a.out)
    except Exception:(a.out/'FAILURE.txt').write_text(traceback.format_exc());raise
