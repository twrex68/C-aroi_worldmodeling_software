"""Construct a D-115 plain on a verified, east-facing straight stretch of LP marine frontage."""
from pathlib import Path
import hashlib
import io
import math

import numpy as np

import cearoi_metric_v1 as planet
from cearoi_native_geom_v1 import NativeTransform
import l3_plains_stage_v153 as plains
from .checkpoint import CheckpointStore
from .completion import canonical_bytes
from .contracts import ContractError, exact_keys
from .district_carver import (LEVEL_PLAIN_FORM, LEVEL_PLAIN_PROFILE, LEVEL_PLAIN_PROFILE_SHA256,
                              NETWORK_FORM_CODE_PATHS)
from .lp_district_window import INPUTS,grid_window
from .lp_level_plain_bindings import AcceptedPlains, MANIFEST, MASKS
from .lp_river_meanders import TRANSFORM, TRANSFORM_SHA
from .lp_terrain_bindings import MODEL, checked_sha
from .obligations import declared
from .refinement_feedback import _writer_lock
from .safe_io import file_identity, load_json


def need(yes, message):
    if not yes:
        raise ContractError(message)


def execute_seaward(profile, root, out, *, resume=False, on_phase=None):
    exact_keys(profile, {'schema','frontage_yx','rows','width_cells','grid_south_row','regional_fall_m_per_km','seed'}, 'seaward plain')
    anchor, rows = profile['frontage_yx'],profile['rows']
    width, south_row = profile['width_cells'],profile['grid_south_row']
    need(len(anchor)==2 and all(type(x) is int for x in anchor) and len(rows)==2 and all(type(x) is int for x in rows),'Integer native face and local row interval required')
    height = rows[1]-rows[0]+1
    need(type(width) is int and type(south_row) is int and min(width,height)>=41 and width*height<=262144 and rows[1]<=south_row,'Unsupported 50 m window')
    grade=profile['regional_fall_m_per_km']
    need(type(grade) in (int,float) and math.isfinite(grade) and grade>0 and type(profile['seed']) is int,'Invalid regional grade or terrain seed')
    root,out=Path(root),Path(out)
    transform_path=root/TRANSFORM
    checked_sha(transform_path,TRANSFORM_SHA)
    transform=NativeTransform.from_json(transform_path)
    lat0,lon0=transform.latlon(anchor[0],anchor[1]+0.5)
    dlat=0.05/planet.KM_PER_DEG
    dlon=dlat/math.cos(math.radians(lat0-south_row*dlat))
    lat=lat0-np.arange(rows[0],rows[1]+1)*dlat
    column=np.arange(1-width,1)+0.5
    lon=lon0+column*dlon
    frame=dict(H=height,W=width,lat_n=float(lat[0]+dlat/2),lon_w=float(lon[0]-dlon/2),
               dlat_deg=dlat,dlon_deg=dlon)
    origin=np.array(transform.latlon(*anchor))
    matrix=np.column_stack([np.array(transform.latlon(anchor[0]+1,anchor[1]))-origin,
                            np.array(transform.latlon(anchor[0],anchor[1]+1))-origin])
    yy,xx=np.broadcast_arrays(lat[:,None]-origin[0],lon[None,:]-origin[1])
    native=np.linalg.solve(matrix,np.stack([yy.ravel(),xx.ravel()]))
    y,x=(np.floor(native+np.asarray(anchor)[:,None]+0.5).astype(int)).reshape(2,height,width)
    box=[int(y.min()),int(x.min()),int(y.max())+1,int(x.max())+1]
    declared.require_inside('lp',box,root=root)
    accepted, placement = AcceptedPlains().window(box)
    ii,jj=y-box[0],x-box[1]
    dry=accepted['accepted_level_plain'][ii,jj]
    partition=root/INPUTS['partition'][0]
    checked_sha(partition,INPUTS['partition'][1])
    wet=grid_window(partition,'cls',box)[ii,jj]==0
    need(wet[:,-1].all() and dry[:,:-1].all() and not wet[:,:-1].any() and not dry[:,-1].any(),
         'Frontage requires a complete strip of eligible land adjoining its native marine cells')
    # Every marine receiver must be one of the existing 0 m controls physically connected to the known outlet.
    coast=MODEL/'evidence/hc27/contact_r1/out/CONTACTS.json'
    coast_id=checked_sha(coast,'adcb9e1c1f47b73b92a780aae2d85872bcbf72933336d6a7f361dd1584b4df31')
    pairs={(tuple(r['plain_yx']),tuple(r['contact_yx'])) for r in load_json(coast)['contacts'] if r['marine_water_stage_m']==0.}
    need(all(((int(a),int(b)),(int(c),int(d))) in pairs for a,b,c,d in zip(y[:,-2],x[:,-2],y[:,-1],x[:,-1])),
         'A requested receiver lacks a documented plain-to-ocean contact')
    scalar=MODEL.parents[1]/LEVEL_PLAIN_PROFILE
    checked_sha(scalar,LEVEL_PLAIN_PROFILE_SHA256)
    targets=load_json(scalar)['typical_values']
    sources=dict(shore_contacts=coast_id,partition=INPUTS['partition'][1],transform=TRANSFORM_SHA,
                 accepted=MANIFEST[1],mask=MASKS[1],scalars=LEVEL_PLAIN_PROFILE_SHA256)
    code={p:file_identity(MODEL.parents[1]/p)['sha256'] for p in NETWORK_FORM_CODE_PATHS}
    code['lp_seaward_plain.py']=file_identity(Path(__file__))['sha256']
    sig=hashlib.sha256(canonical_bytes(dict(profile=profile,sources=sources,code=code))).hexdigest()
    out.mkdir(parents=True,exist_ok=True)
    with _writer_lock(out/'coast.lock'):
        store=CheckpointStore(out/'journal',sig,max_blob_bytes=50*height*width+65536,max_entries=1)
        existing=store.recover()
        if existing:
            need(resume,'Existing coastal heights require explicit resume')
            return existing[0]['state']
        dx=planet.KM_PER_DEG*1000*dlon*np.cos(np.radians(lat))
        distance=np.maximum(-column[None,:]*dx[:,None],0.)
        # The shore boundary is the native face between the two signed centres.
        # The first sea centre lies half a fine step beyond that boundary.
        base=(distance*(grade/1000.)).astype(np.float32)
        interior_anchors=np.zeros(dry.shape,bool)
        boundary=np.zeros_like(dry)
        boundary[[0,-1],:]=True
        boundary[:,[0,-1]]=True
        settings=dict(form=LEVEL_PLAIN_FORM,raise_relief_factor=2.,max_lower_m=1.55*targets['relief_1km_mw_m'])
        z,network,report=plains.carve_reference_district_network_first_form(
            base,interior_anchors,boundary,wet,targets,metric_frame=frame,spacing_m=50.,seed=profile['seed'],
            enabled=True,taper_m=1000.,construction=settings)
        need(report['component_drainage_pass'] and (z[wet]==0).all() and (z[dry]>0).all(),'Lost fixed marine surface or a dry drainage path')
        need(np.any(z[dry]!=base[dry]),'Missing 50 m terrain construction')
        state=dict(schema='lp-seaward-plain-height-v1',request=profile,placement=placement,frame=frame,
                   native_bbox=box,datum='planet mean sea level',pitch_y_m=50.,
                   pitch_x_range_m=[float(dx.min()),float(dx.max())],regional_grade_m_per_km=grade,
                   land_cells=int(dry.sum()),marine_stage_cells=int(wet.sum()),constructor=LEVEL_PLAIN_FORM,
                   targets=targets,source_sha256=sources,code_sha256=code,all_drain=True,
                   sea_stage_m=0.,conditioning_applied=report['conditioning_applied'],
                   maximum_terrain_lift_m=float((z-base).max()),minimum_land_m=float(z[dry].min()),maximum_land_m=float(z[dry].max()),
                   shoreline_basis='native shared face; 50 m terrain sample centres on either side',
                   regional_boundary_basis='generated seaward grade at side and landward margins',
                   full_sheet_complete=False,shape_acceptance='unreviewed')
        fields=dict(land_height_m=np.where(dry,z,np.nan),water_surface_m=np.where(wet,z,np.nan),receiver=network['receiver'],
                    native_y=y.astype(np.int16),native_x=x.astype(np.int16),latitude=lat,longitude=lon)
        with io.BytesIO() as stream:
            np.savez_compressed(stream,**fields)
            store.commit(stream.getvalue(),state,on_phase=on_phase)
        return state
