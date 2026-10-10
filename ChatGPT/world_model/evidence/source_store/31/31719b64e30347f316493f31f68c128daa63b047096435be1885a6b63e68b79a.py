"""Independent saved-patch/source verification; imports no correction producer."""
from collections import deque
import math
from pathlib import Path
import re
import numpy as np
from PIL import Image
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json
PROFILE=PKG/'profiles/carrand_outlet_correction_v1.json'


def worker(report):
    cfg=load_json(PROFILE); work=PKG/'evidence/carrand_outlet_corrected_v3.work'
    receipt=load_json(PKG/'evidence/carrand_outlet_corrected_v3.json'); control=load_json(work/'CARRAND_OUTLET_CORRECTED_v1.json')
    source=ROOT/cfg['source_view']; mask_path=ROOT/cfg['mask']; base=load_json(ROOT/cfg['base_control'])
    checks={}
    checks['bounded_correction_passed']=receipt['passed'] and receipt['accounting']['active_processes']==0 and not receipt['changed']
    checks['artifact_bytes']=all(file_identity(work/name)==identity for name,identity in receipt['result']['artifacts'].items())
    checks['original_inputs_unchanged']=all(file_identity(ROOT/cfg[k])['sha256']==cfg[k+'_sha256'] for k in ('author_image','base_plate','base_control','source_view','mask'))
    with np.load(source,allow_pickle=False) as a: land=a['land_final']; owners=a['water_feature_id']; classes=a['cls']
    before=(land==0)|(owners>0)
    with np.load(work/'CARRAND_OUTLET_TOPOLOGY_PATCH_v1.npz',allow_pickle=False) as a: removed=a['remove_artificial_barrier']; after=a['wet_after']
    checks['boolean_patch_shape']=removed.dtype==bool and after.dtype==bool and removed.shape==after.shape==before.shape
    checks['only_dry_to_wet']=np.array_equal(after,before|removed) and not np.any(removed&before) and np.all(classes[removed]==12)
    checks['all_existing_water_retained']=bool(np.all(after[before]))
    oy,ox=cfg['source_view_origin_yx']; y0,y1,x0,x1=control['registration']['annotation_native_bbox_y0_y1_x0_x1']
    ry,rx=np.nonzero(removed); gy,gx=ry+oy,rx+ox
    checks['removal_inside_author_mark']=bool(np.all((gy>=y0)&(gy<=y1)&(gx>=x0)&(gx<=x1)))
    # An independent scan-line oracle: F=source freshwater, L=source dry land,
    # M=source marine water. The marked F-L-M bridges must all become open water.
    expected=np.zeros(removed.shape,bool); row_count=0
    for y in range(math.ceil(y0),math.floor(y1)+1):
        xs=list(range(math.ceil(x0),math.floor(x1)+1))
        text=''.join('F' if owners[y-oy,x-ox]==5 else 'M' if land[y-oy,x-ox]==0 else 'L' for x in xs)
        found=list(re.finditer(r'F+(?P<barrier>L+)M+',text))
        for match in found:
            left,right=match.span('barrier'); expected[y-oy,np.array(xs[left:right])-ox]=True; row_count+=1
    checks['whole_strip_removed_not_pinhole']=np.array_equal(expected,removed) and row_count==control['patch']['removed_cells']*0+control['patch']['removed_bbox_y0_y1_x0_x1'][1]-control['patch']['removed_bbox_y0_y1_x0_x1'][0]
    checks['unmarked_natural_banks_unchanged']=np.array_equal(after[~removed],before[~removed])
    def connected(wet,start,goal):
        ylo,yhi,xlo,xhi=cfg['north_route_bbox_y0_y1_x0_x1']; visited=set([tuple(start)]); queue=deque([tuple(start)])
        while queue:
            y,x=queue.popleft()
            if (y,x)==tuple(goal): return True
            for q in ((y-1,x),(y+1,x),(y,x-1),(y,x+1)):
                if ylo<=q[0]<yhi and xlo<=q[1]<xhi and q not in visited and wet[q[0]-oy,q[1]-ox]: visited.add(q); queue.append(q)
        return False
    topology=control['topology']; start=topology['freshwater_source_native_yx']; foot=topology['falls_foot_native_yx']; head=topology['falls_head_native_yx']
    checks['independent_before_after_connection']=not connected(before,start,foot) and connected(after,start,foot) and connected(after,start,head)
    route=np.array(topology['northward_water_only_guide_native_yx']); rr=route-[oy,ox]
    checks['northward_marine_water_guide']=np.array_equal(route[0],foot) and route[-1,0]<route[0,0] and np.all(np.diff(route[:,0])<=0) and np.all(np.abs(np.diff(route,axis=0)).sum(axis=1)==1) and np.all(land[rr[:,0],rr[:,1]]==0)
    checks['source_falls_geometry_preserved']=control['falls']['course_native_yx']==base['falls_course_native_yx'] and control['falls']['steps']==base['steps'] and control['falls']['registered_bbox']==base['registered_bbox']
    # Independent finite spherical strip integration (axis-aligned native LP only).
    t=load_json(PKG/'evidence/carrand_individual_masks_v1.work/worker.json')['geometry']['transform']
    radius=load_json(PKG/'profiles/cearoi_v1.json')['planet']['radius_m']; areas=[]
    if t[2]!=0 or t[4]!=0: raise ValueError('Oracle requires axis-aligned native LP')
    for row in np.unique(gy):
        n=int(np.sum(gy==row)); lat=t[3]+t[5]*row; lo,hi=sorted([lat-t[5]/2,lat+t[5]/2])
        areas.append(n*radius**2*abs(math.radians(t[1]))*(math.sin(math.radians(hi))-math.sin(math.radians(lo))))
    area=math.fsum(areas)/1e6; relative=abs(area-control['patch']['removed_area_km2'])/area
    checks['independent_removed_area']=relative<1e-10 and int(removed.sum())==control['patch']['removed_cells']
    roots=load_json(PKG/'evidence/carrand_receiving_bindings_v1.work/CARRAND_RECEIVING_BINDINGS_v1.json')['primary_bindings']
    checks['receiving_mouths_unmodified']=not any(removed[int(math.floor(v['mouth_native_yx'][0]+.5))-oy,int(math.floor(v['mouth_native_yx'][1]+.5))-ox] for v in roots.values())
    with Image.open(ROOT/cfg['author_image']) as im: marked=np.array(im.convert('RGB'))
    with Image.open(ROOT/cfg['base_plate']) as im: original=np.array(im.convert('RGB'))
    a,b,c,d=cfg['black_annotation_search_px']; outside=np.ones(marked.shape[:2],bool); outside[b:d,a:c]=False
    checks['exact_image_registration']=marked.shape==original.shape and np.array_equal(marked[outside],original[outside])
    checks['salinity_not_invented']=control['salinity']['sequence']==['freshwater','brackish','marine'] and control['salinity']['concentrations'] is None and control['salinity']['mixing_extent'] is None and control['salinity']['tides'] is None
    checks['no_terrain_adoption_claim']=not control['stage_integration']['original_terrain_modified'] and not control['stage_integration']['original_partition_modified'] and not control['stage_integration']['physical_terrain_ready']
    checks={k:bool(v) for k,v in checks.items()}; failed=[k for k,v in checks.items() if not v]
    write_new_json(report,dict(passed=not failed,checks=checks,failed=failed,removed_cells=int(removed.sum()),independent_removed_area_km2=area,relative_area_difference=relative,
        changed_row_count=row_count,correction_control_identity=file_identity(work/'CARRAND_OUTLET_CORRECTED_v1.json'),
        scope='Native topology patch and source-preservation verification. Does not certify final terrain heights, flowing grades, salinity, discharge or bed geometry.'))


if __name__=='__main__': raise SystemExit(bounded.run(__file__,PROFILE,worker))
