"""Propose Saral-Carrand canyon/river planform with the inherited seeded bends.

No river discharge, grade, water level, depth or modified terrain is produced.
The multiscale branch tree is proposed geometry, never a derived catchment.
"""
from pathlib import Path
import math
import sys
import numpy as np
from scipy import ndimage as ndi
from PIL import Image,ImageDraw,ImageFont
import carrand_bounded_job_v1 as bounded
import inventory_carrand_v4 as inv
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json

LEGACY=ROOT/'v3_new_world/modeling/scripts'
sys.path.insert(0,str(LEGACY))
import cearoi_channels_v1 as CH
import cearoi_seeds_v1 as SS
PROFILE=PKG/'profiles/saral_connection_design_v3.json'


def worker(report):
    cfg=load_json(PROFILE)
    paths={k:ROOT/cfg[k] for k in ('mask_receipt','mask','crop','terrain','geometry_profile')}
    identities={k:{'path':str(p),**file_identity(p)} for k,p in paths.items()}
    if identities['terrain']['sha256']!=cfg['terrain_sha256']: raise ValueError('Terrain identity')
    receipt=load_json(paths['mask_receipt'])
    if not receipt['passed'] or file_identity(paths['mask'])!=receipt['result']['artifacts'][paths['mask'].name]: raise ValueError('Mask evidence')
    y0,y1,x0,x1=cfg['window_y0_y1_x0_x1']; oy,ox=cfg['mask_origin_yx']
    cut=(slice(y0-oy,y1-oy),slice(x0-ox,x1-ox))
    with np.load(paths['mask'],allow_pickle=False) as a: mask=a['water_feature_id'][cut].copy()
    with np.load(paths['crop'],allow_pickle=False) as a: cls=a['cls'][cut].copy(); land=a['land_final'][cut].copy()
    H,W=mask.shape
    with paths['terrain'].open('rb') as stream:
        shape,dtype=inv.npy_header(stream,np); offset=stream.tell()
        z=np.empty((H,W),np.float32)
        for row in range(H):
            stream.seek(offset+((row+y0)*shape[1]+x0)*dtype.itemsize)
            z[row]=np.frombuffer(stream.read(W*dtype.itemsize),dtype=dtype)
    original=mask==6
    starts=original&ndi.binary_dilation(mask==4,iterations=4)
    ends=original&ndi.binary_dilation(mask==1,iterations=4)
    base=CH._bfs_path(original,starts,ends)
    if base is None: raise ValueError('General connection does not join lakes')
    def attach(point,code):
        yy,xx=np.nonzero(mask==code); idx=np.argmin((yy-point[0])**2+(xx-point[1])**2)
        return np.array([yy[idx],xx[idx]],np.float64)
    base=np.vstack((attach(base[0],4),base,attach(base[-1],1)))
    valid=(land>0)&~np.isin(mask,(1,2,3,4,5))&~np.isin(cls,(0,1,4,5,7,8,9,10))
    # The old ink must not act as an artificially low trench attracting the new course.
    background=z.copy(); nearest=ndi.distance_transform_edt(original,return_distances=False,return_indices=True)
    background[original]=z[tuple(nearest[:,original])]; del nearest
    course=CH.meander_course(base,cfg['seed'],(cfg['feature_key'],'main'),cfg['main_corridor_native_cells'],
        cfg['shape_scale_native_cells'],terrain=background,valid=valid,h=cfg['resample_cells'],n_waves=cfg['waves'])
    course=CH.meander_course(course,cfg['seed'],(cfg['feature_key'],'nested'),cfg['nested_corridor_native_cells'],
        cfg['nested_shape_scale_native_cells'],terrain=background,valid=valid,h=1.,n_waves=8,terrain_gain=.15,terrain_iters=1)
    if not np.array_equal(course[[0,-1]],base[[0,-1]]): raise ValueError('Endpoint drift')
    if not np.isfinite(course).all(): raise ValueError('Nonfinite main course')
    # Dense sampling independently verifies the legacy validity shrink really succeeded.
    course,_=CH._resample(course,.4)
    def cells(line):
        dense,_=CH._resample(line,.4); q=np.rint(dense).astype(int)
        if np.any(q<0) or np.any(q[:,0]>=H) or np.any(q[:,1]>=W): return None
        return q
    q=cells(course)
    if q is None: raise ValueError('Course outside design crop')
    # Allow entry/exit through the first/last eight samples, independently measured below.
    bad=~valid[q[:,0],q[:,1]]
    interior_bad=int(bad[8:-8].sum())
    if interior_bad: raise ValueError('Main course enters excluded cells: '+str(interior_bad))
    branches=[]; rejected=[]; rng=SS.rng(cfg['seed'],cfg['feature_key'],'branches')
    def intersects(line,other):
        c=other[:-1]; d=other[1:]; delta=d-c
        for a,b in zip(line[:-1],line[1:]):
            overlap=(np.maximum(np.minimum(a,b),np.minimum(c,d))<=np.minimum(np.maximum(a,b),np.maximum(c,d))).all(axis=1)
            cc,dd,cd=c[overlap],d[overlap],delta[overlap]
            if not len(cc): continue
            ab=b-a
            s1=ab[0]*(cc[:,1]-a[1])-ab[1]*(cc[:,0]-a[0]); s2=ab[0]*(dd[:,1]-a[1])-ab[1]*(dd[:,0]-a[0])
            s3=cd[:,0]*(a[1]-cc[:,1])-cd[:,1]*(a[0]-cc[:,0]); s4=cd[:,0]*(b[1]-cc[:,1])-cd[:,1]*(b[0]-cc[:,0])
            if np.any((s1*s2 < -1e-10)&(s3*s4 < -1e-10)): return True
        return False
    # Proposed side-valley hierarchy; one attachment per branch, no water source assigned.
    def branch(parent_id,parent,at,length,side,depth,key):
        p=parent[at]; tangent=parent[min(at+2,len(parent)-1)]-parent[max(0,at-2)]
        tangent/=max(np.linalg.norm(tangent),1e-9); normal=np.array([-tangent[1],tangent[0]])*side
        head=p+length*normal-length*.30*tangent
        line=CH.meander_course(np.array([head,p]),cfg['seed'],(cfg['feature_key'],key),max(1.5,length*.16),
            max(1,length*.16),h=.5,n_waves=2)
        q=cells(line)
        if q is None or not valid[q[:,0],q[:,1]].all(): rejected.append({'id':key,'reason':'outside allowed land'}); return
        if intersects(line,course) or any(intersects(line,f['course']) for f in branches):
            rejected.append({'id':key,'reason':'undeclared crossing'}); return
        fid='saral.'+key
        branches.append({'id':fid,'parent':parent_id,'junction_parent_vertex':int(at),'depth':depth,'course':line})
        if depth<cfg['branch_levels']:
            for j,f in enumerate((.37,.67)):
                branch(fid,line,int(f*(len(line)-1)),length*float(rng.uniform(.32,.46)),(-1 if j else 1),depth+1,key+'.'+str(j))
    fractions=[]
    for f in rng.uniform(.07,.93,150):
        if all(abs(f-g)>.04 for g in fractions): fractions.append(float(f))
        if len(fractions)>=cfg['branch_candidates']: break
    for i,f in enumerate(sorted(fractions)):
        branch('saral.main',course,int(f*(len(course)-1)),float(rng.uniform(*cfg['branch_length_native_cells'])),int(rng.choice((-1,1))),1,str(i))
    world,frame=inv.geometry(load_json(paths['geometry_profile']))
    def native(line): return line+np.array([y0,x0])
    main_length=inv.length_km(native(course),world,frame); chord=inv.length_km(native(course[[0,-1]]),world,frame)
    all_features=[{'id':'saral.main','parent':None,'depth':0,'course':course}]+branches
    features=[]
    for f in all_features:
        row={k:v for k,v in f.items() if k!='course'}; row['course_native_yx']=native(f['course']).tolist()
        row['length_km']=inv.length_km(native(f['course']),world,frame); row['status']='proposed planform; no flow or level assigned'; features.append(row)
    # O(n^2) crossing check on simplified main segments; branches remain proposed and explicitly unvalidated for crossings.
    simplified=course[::5]; simplified=np.vstack((simplified,course[-1]))
    def cross(a,b,c): return (b[1]-a[1])*(c[0]-a[0])-(b[0]-a[0])*(c[1]-a[1])
    crossings=0
    for i,(a,b) in enumerate(zip(simplified[:-1],simplified[1:])):
        for c,d in zip(simplified[i+2:-1],simplified[i+3:]):
            if cross(a,b,c)*cross(a,b,d)<0 and cross(c,d,a)*cross(c,d,b)<0: crossings+=1
    if crossings: raise ValueError('Main-course self crossing')
    control=report.with_name('SARAL_CONNECTION_PLANFORM_v3.json')
    write_new_json(control,dict(schema='saral-connection-planform-v1',status=cfg['status'],source_lake='cearoi.lake.saral',destination_lake='cearoi.lake.carrand',
        surface_elevations_m=None,bed_elevations_m=None,widths_m=None,discharges_m3s=None,features=features,
        feature_tree_only=True,hydraulic_graph_validated=False,branch_proper_crossings_checked=True,
        parameter_semantics=cfg['parameters_note'],seed_schema=SS.SEED_SCHEMA,seed=cfg['seed'],feature_key=cfg['feature_key']))
    # Physical source terrain is context only; artistic line widths never become metric widths.
    gy,gx=np.gradient(z); shade=np.clip(.80+gx*.0008-gy*.0012,.30,1)
    rgb=(np.array([219,211,184])[None,None,:]*shade[:,:,None]).astype(np.uint8)
    rgb[mask==4]=[76,166,192]; rgb[mask==1]=[62,139,196]
    display=Image.fromarray(rgb).resize((1560,780),Image.Resampling.BILINEAR)
    im=Image.new('RGB',(1800,1060),'white'); im.paste(display,(120,142)); d=ImageDraw.Draw(im)
    title=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',29); font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',21); small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',17)
    def points(line): return [(120+x*1.5,142+y*1.5) for y,x in line]
    d.line(points(base),fill=(220,170,120),width=3)
    for f in reversed(branches):
        d.line(points(f['course']),fill=(110,88,62),width=max(1,5-f['depth']))
    d.line(points(course),fill=(114,88,60),width=13)
    d.line(points(course),fill=(232,212,168),width=8)
    d.line(points(course),fill=(32,104,141),width=3)
    d.text((120,20),'Saral → Carrand | proposed canyon / river layout',font=title,fill=(25,41,57))
    d.text((120,62),'Multiscale bends and branching side canyons; exact lake attachments preserved.',font=font,fill=(25,41,57))
    d.text((120,95),'PLANFORM ONLY — old F80 terrain shown for context; no new elevations, widths, beds or water flows.',font=font,fill=(158,76,22))
    for label,point,offset in [('Saral',base[0],(-70,32)),('Carrand',base[-1],(12,-38))]:
        u,v=points([point])[0]; d.ellipse((u-5,v-5,u+5,v+5),fill=(154,40,35)); d.text((u+offset[0],v+offset[1]),label,font=font,fill=(25,41,57))
    for y in range(2000,2520,100): d.text((53,142+(y-y0)*1.5-9),str(y),font=small,fill='black')
    for x in range(2400,3350,200): d.text((120+(x-x0)*1.5-20,119),str(x),font=small,fill='black')
    d.text((120,944),f'Main course {main_length:,.1f} km; end-to-end sinuosity {main_length/chord:.3f}. {len(branches)} proposed side branches across three levels.',font=font,fill=(25,41,57))
    d.text((120,978),'Pale orange: general connection. Blue: proposed river. Brown: schematic canyon / tributary forms; stroke widths are not to scale.',font=small,fill=(25,41,57))
    d.text((120,1008),'Native coordinate axes; north up. Branch catchments, cross-connections, downstream grades and incision remain to be validated.',font=small,fill=(25,41,57))
    plate=report.with_name('SARAL_CONNECTION_PLANFORM_v3.png'); im.save(plate)
    for k,p in paths.items():
        if file_identity(p)!={v:identities[k][v] for v in ('sha256','bytes')}: raise ValueError('Changed input')
    write_new_json(report,dict(schema='saral-connection-planform-evidence-v1',passed=True,solve_ready=False,author_visual_approval=False,
        identities=identities,main_length_km=main_length,endpoint_sinuosity=main_length/chord,endpoints_native_yx=native(course[[0,-1]]).tolist(),
        main_excluded_interior_samples=interior_bad,main_simplified_crossings=crossings,branch_count=len(branches),rejected_branch_candidates=rejected,
        branch_proper_crossings_checked=True,artifacts={p.name:file_identity(p) for p in (control,plate)},
        scope='Geometric proposal only. Internal branch tree records attachment, not validated catchments or hydraulic closure.'))


if __name__=='__main__':
    raise SystemExit(bounded.run(__file__,PROFILE,worker,[Path(inv.__file__),LEGACY/'cearoi_channels_v1.py',LEGACY/'cearoi_seeds_v1.py']))
