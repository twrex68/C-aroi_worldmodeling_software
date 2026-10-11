"""Physical side-canyon proposal on the exact accepted Saral branch tree.

Reference water surfaces size the channels; they do not assert perennial flow.
The design is held for visual approval before terrain adoption.
"""
from pathlib import Path
import hashlib
import numpy as np
from scipy.ndimage import map_coordinates
from carrand_bounded_job_v1 import ROOT, PKG, load_json, file_identity, write_new_json, run
import inventory_carrand_v4 as inv

PROFILE=PKG/'profiles/saral_tributaries_design_v1.json'


def worker(report):
    p=load_json(PROFILE)
    for row in p['inputs'].values():
        assert file_identity(ROOT/row['path'])['sha256']==row['sha256']
    route=load_json(ROOT/p['inputs']['route']['path'])
    main=load_json(ROOT/p['inputs']['main_sections']['path'])
    assert file_identity(ROOT/main['payload']['path'])['sha256']==main['payload']['sha256']
    with np.load(ROOT/main['payload']['path'],allow_pickle=False) as a:
        known={'saral.main':{k:a[k] for k in a.files}}
    with np.load(ROOT/p['inputs']['regional_support']['path'],allow_pickle=False) as a:
        coarse=a['coarse_plain_datum_m'];origin=a['native_origin_yx']
    step=load_json(ROOT/p['inputs']['scaffold']['path'])['parameters']['coarse_step_native_cells']
    world,frame=inv.geometry(load_json(ROOT/p['inputs']['geometry']['path']))
    t=frame.transform;rad=world.planet.radius_m/1000
    rows=[];payload={};checks={};samples=[]
    for f in route['features'][1:]:
        ident=f['id'];rank=f['depth'];parent=known[f['parent']];j=f['junction_parent_vertex']
        line=np.asarray(f['course_native_yx']);lat=np.radians(t[3]+t[5]*line[:,0]);lon=np.radians(t[0]+t[1]*line[:,1])
        xyz=np.c_[np.cos(lat)*np.cos(lon),np.cos(lat)*np.sin(lon),np.sin(lat)]
        ds=2*rad*np.arctan2(np.linalg.norm(np.diff(xyz,axis=0),axis=1),np.linalg.norm(xyz[:-1]+xyz[1:],axis=1))
        s=np.r_[0,np.cumsum(ds)];length=s[-1];u=s/length
        datum=map_coordinates(coarse,[(line[:,0]-origin[0])/step,(line[:,1]-origin[1])/step],order=1,mode='nearest').astype(float)
        phase=int.from_bytes(hashlib.sha256(ident.encode()).digest()[:4],'big')/2**32*2*np.pi
        mouth_water=float(parent['water_m'][j]);mouth_depth=float(parent['depth_m'][j]);parent_width=float(parent['width_km'][j])
        mouth_width=parent_width*{1:.42,2:.46,3:.48}[rank]
        nominal_width=min({1:.65,2:.22,3:.065}[rank]*np.sqrt(length/{1:130,2:50,3:20}[rank]),mouth_width*.78)
        width=nominal_width*(.40+.60*u)*(1+.10*np.sin(6*np.pi*u+phase)*np.sin(np.pi*u))
        join=np.clip((u-.86)/.14,0,1);join=join*join*(3-2*join)
        width=width*(1-join)+mouth_width*join
        normal_depth=min({1:24.,2:10.,3:4.}[rank]*(.8+.2*np.cos(phase)),mouth_depth*.70)
        depth=normal_depth*(.4+.6*u)*(1-join)+mouth_depth*join
        # Reference grades adapt to coarse head support. A positive lower
        # bound remains an explicit source-land fitting demand where necessary.
        minimum_grade={1:.12,2:.20,3:.30}[rank]
        desired_grade={1:.8,2:1.4,3:2.4}[rank]*(1+.18*np.sin(phase))
        available=max(0.,datum[0]-mouth_water-15.)
        rise=max(minimum_grade*length,min(desired_grade*length,available))
        water=mouth_water+rise*((1-u)+.20*np.sin(np.pi*u)/np.pi)
        water[-1]=mouth_water;depth[-1]=mouth_depth;width[-1]=mouth_width
        bed=water-depth
        rim_base={1:120.,2:80.,3:45.}[rank]
        left=rim_base*(.85+.22*np.sin(2*np.pi*u+phase)+.12*np.sin(7*np.pi*u))
        right=rim_base*(.90+.20*np.sin(3*np.pi*u+phase+.6))
        terrace={1:.26,2:.11,3:.035}[rank]*(.65+.55*np.sin(3*np.pi*u+phase)**2)
        left_angle=27+8*np.sin(4*np.pi*u+phase);right_angle=31+9*np.sin(5*np.pi*u+phase+.8)
        dry_height={1:12.,2:8.,3:4.}[rank]
        a=dict(native_yx=line,chainage_km=s,water_m=water,bed_m=bed,depth_m=depth,width_km=width,left_rim_above_water_m=left,right_rim_above_water_m=right,terrace_km=terrace,left_angle_deg=left_angle,right_angle_deg=right_angle,regional_support_m=datum)
        known[ident]=a;key=f'b{len(rows):02d}'
        for name,value in a.items():payload[key+'_'+name]=value
        support_gap=water-datum
        row=dict(id=ident,parent=f['parent'],parent_vertex=j,rank=rank,payload_prefix=key,vertices=len(line),length_km=float(length),width_min_max_m=[float(width.min()*1000),float(width.max()*1000)],interior_depth_min_max_m=[float(depth[u<.86].min()),float(depth[u<.86].max())],mouth_depth_m=mouth_depth,mouth_water_m=mouth_water,head_water_m=float(water[0]),reference_water_rise_m=float(rise),mean_reference_grade_m_per_km=float(rise/length),maximum_water_above_coarse_support_m=float(max(0,support_gap.max())),samples_water_above_coarse_support=int(np.count_nonzero(support_gap>0)),dry_terrace_height_m=dry_height)
        rows.append(row)
        checks[ident+'_valid']=bool(np.all(np.diff(water)<0) and np.all(np.diff(bed)<0) and np.all(width>0) and np.all(depth>0) and bed[-1]==parent['bed_m'][j] and water[-1]==parent['water_m'][j] and np.array_equal(line[-1],parent['native_yx'][j]))
        if ident in ['saral.6','saral.6.0','saral.6.0.0']:
            i=int(np.argmin(abs(u-.55)));half=width[i]/2
            offsets=[-half-terrace[i]-(left[i]-dry_height)/np.tan(np.radians(left_angle[i]))/1000,-half-terrace[i],-half,-half*.38,half*.38,half,half+terrace[i]*.8,half+terrace[i]*.8+(right[i]-dry_height)/np.tan(np.radians(right_angle[i]))/1000]
            samples.append(dict(id=['A','B','C'][rank-1],feature_id=ident,rank=rank,vertex=i,native_yx=line[i].tolist(),water_m=float(water[i]),width_m=float(width[i]*1000),depth_m=float(depth[i]),rim_span_km=offsets[-1]-offsets[0],offset_km=[float(v) for v in offsets],height_above_water_m=[float(left[i]),dry_height,0.,-float(depth[i]),-float(depth[i]),0.,dry_height,float(right[i])]))
    dest=report.parent/'SARAL_TRIBUTARY_SECTIONS_v1.npz'
    with dest.open('xb') as stream:np.savez_compressed(stream,**payload)
    control=report.parent/'SARAL_TRIBUTARY_SECTIONS_v1.json'
    rec=dict(schema='saral-tributary-sections-proposal-v1',inputs=p['inputs'],payload=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest)),branches=rows,sections=samples,counts={str(k):sum(r['rank']==k for r in rows) for k in [1,2,3]},branch_total_length_km=sum(r['length_km'] for r in rows),maximum_water_above_coarse_support_m=max(r['maximum_water_above_coarse_support_m'] for r in rows),checks=checks,approved=False,terrain_adopted=False,hydrology_computed=False,flow_permanence=None,discharge=None,scope='Side-canyon widths, illustrative reference-water/bed profiles and varied terraces/rims on all 77 accepted courses. Deeper junction pools meet parent centre beds exactly. Reference water does not assert perennial flow. Swept confluences, protected land, rim blending, source/plain means and hydraulic forcing remain unproven.',question='Accept the hierarchy of broad tributary canyons, smaller branches and narrow headwater gullies, including deeper junction pools?')
    write_new_json(control,rec)
    write_new_json(report,dict(passed=bool(all(checks.values())),control=dict(path=control.relative_to(ROOT).as_posix(),**file_identity(control)),checks=checks,scope=rec['scope']))


if __name__=='__main__':
    raise SystemExit(run(__file__,PROFILE,worker,extra_sources=[Path(inv.__file__)]))
