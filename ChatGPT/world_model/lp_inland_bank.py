"""LP 24/74 inland river-bank terrain locked to its signed river and local regional land."""
import hashlib
import io
from pathlib import Path

import numpy as np
import cearoi_metric_v1 as planet
import l3_plains_stage_v153 as plains
from .checkpoint import CheckpointStore
from .completion import canonical_bytes
from .contracts import ContractError
from .district_carver import LEVEL_PLAIN_FORM, LEVEL_PLAIN_PROFILE, LEVEL_PLAIN_PROFILE_SHA256, NETWORK_FORM_CODE_PATHS
from .district_descriptors_v5 import generated_metric_summary
from .district_descriptors import _priority_flood
from .lp_district_window import INPUTS,grid_window
from .lp_drawn_channel_stages import NETWORK,NETWORK_SHA256
from .lp_level_plain_bindings import AcceptedPlains
from .lp_terrain_bindings import MODEL,checked_sha
from .obligations import declared
from .refinement_feedback import _writer_lock
from .safe_io import file_identity,load_json

PLAN=MODEL/'evidence/ba28/plan_r2/out/FRAME.json'
PLAN_SHA='a55f55a31954f1619ce92be7e8ce98724b47b92250e36b29e58c2a6d9113290c'
REG=MODEL/'evidence/ro28/region_r1/out'
CROP=(2303,7103,2401,7201)
Y0,X0=2332,7104


def need(flag,why):
    if not flag:
        raise ContractError(why)


def handoff(native,classes,start,first_height,water,pitch_y,pitch_x):
    """Follow the actual dry regional slope from an eastern 50 m edge to a mapped recipient."""
    y,x=map(int,start)
    path=[]
    previous=first_height
    while True:
        if classes[y,x]==0:
            path.append((y+CROP[0],x+CROP[1],0.))
            break
        if classes[y,x]==3 and (y+CROP[0],x+CROP[1]) in water:
            stage=water[y+CROP[0],x+CROP[1]]
            need(stage<previous,'Receiving channel lies above the incoming plain')
            path.append((y+CROP[0],x+CROP[1],stage))
            break
        value=native[y,x]
        need(np.isfinite(value) and value<previous,'Regional handoff is blocked')
        path.append((y+CROP[0],x+CROP[1],float(value)))
        choices=[]
        for dy,dx in ((-1,0),(0,-1),(0,1),(1,0)):
            v,u=y+dy,x+dx
            if not (0<=v<classes.shape[0] and 0<=u<classes.shape[1]):continue
            neighbour=0. if classes[v,u]==0 else water.get((v+CROP[0],u+CROP[1]),native[v,u])
            if np.isfinite(neighbour) and neighbour<value:
                choices.append((float((value-neighbour)/(pitch_y if dy else pitch_x[y])),v,u))
        need(choices,'No lower native face-connected recipient at '+str(path[-1]))
        _,y,x=max(choices)
        previous=value
    return [list(point) for point in path]


def execute(root,out,*,resume=False):
    root,out=Path(root),Path(out)
    declared.require_inside('lp',CROP,root=root)
    checked_sha(PLAN,PLAN_SHA)
    plan=load_json(PLAN)
    for filename,key in [('REGIONAL_BASE.npz','regional_sha256'),('REGIONAL_STAGE.json','stage_sha256')]:
        checked_sha(REG/filename,plan[key])
    checked_sha(NETWORK,NETWORK_SHA256)
    profile=MODEL.parents[1]/LEVEL_PLAIN_PROFILE
    checked_sha(profile,LEVEL_PLAIN_PROFILE_SHA256)
    scalars=load_json(profile)
    targets=scalars['typical_values']
    partition=root/INPUTS['partition'][0]
    checked_sha(partition,INPUTS['partition'][1])
    sources=dict(plan=PLAN_SHA,regional=plan['regional_sha256'],stage=plan['stage_sha256'],network=NETWORK_SHA256,
                 scalars=LEVEL_PLAIN_PROFILE_SHA256,partition=INPUTS['partition'][1])
    code={p:file_identity(MODEL.parents[1]/p)['sha256'] for p in NETWORK_FORM_CODE_PATHS}
    code['lp_inland_bank.py']=file_identity(Path(__file__))['sha256']
    signature=hashlib.sha256(canonical_bytes(dict(code=code,sources=sources))).hexdigest()
    out.mkdir(parents=True,exist_ok=True)
    with _writer_lock(out/'bank.lock'):
        store=CheckpointStore(out/'journal',signature,max_blob_bytes=3000000,max_entries=1)
        old=store.recover()
        if old:
            need(resume,'Existing bank journal requires explicit resume')
            return old[0]['state']
        frame=plan['frame'];h,w=frame['H'],frame['W']
        sy,sx=plan['native_steps_yx']
        t=np.arange(h)/sy
        c=np.arange(w)/sx
        native_rows=Y0+np.floor(t+.5).astype(int)
        native_cols=X0+np.floor(c+.5).astype(int)
        box=plan['box']
        accepted=AcceptedPlains().window(box)[0]['accepted_level_plain']
        cls=grid_window(partition,'cls',CROP)
        native_class=cls[(native_rows-CROP[0])[:,None],(native_cols-CROP[1])[None,:]]
        wet=native_class==3
        dry=native_class==12
        need(np.all(wet^dry) and np.all(accepted[(native_rows-box[0])[:,None],native_cols-box[1]]==dry),'Lost signed plain or channel footprint')
        lat=frame['lat_n']-(np.arange(h)+.5)*frame['dlat_deg']
        lon=frame['lon_w']+(np.arange(w)+.5)*frame['dlon_deg']
        lake=plan['global_lake_stage_m']
        nodes=plan['stops']
        head=np.interp(t,[0,1,2],[r['stage_fraction'] for r in nodes])
        water=head*lake
        with np.load(NETWORK,allow_pickle=False) as net:
            native_water={tuple(k):v*lake for k,v in zip(net['native_yx'],net['stage_fraction'])}
        with np.load(REG/'REGIONAL_BASE.npz',allow_pickle=False) as region:
            regional=region['regional_ground_m'][CROP[0]-1720:CROP[2]-1720,CROP[1]-6120:CROP[3]-6120].copy()
        plain=np.array([r['regional_plain'] for r in nodes])
        lip=np.interp(t,[0,1,2],plain[:,0])
        raw=lip-30.
        # A downstream decrease is required even where the next native plain rises slightly.
        floor=water+np.minimum.accumulate(raw-water)
        need(np.all(floor<water) and np.all(np.diff(floor)<0),'Valley floor cannot satisfy the signed stages')
        terrace_col=int(np.ceil(1.5*sx))
        east=c[terrace_col:]
        columns=np.arange(1,plain.shape[1]+1)
        # The classes change at native x7104.5. The next complete dry cell forms the bank.
        # A constant regional adjustment at the eastward face of that cell joins its crest
        # to the ordinary plain without altering the regional grade at the outer boundary.
        base=np.empty((h,len(east)))
        for j,k in enumerate(east):
            val=np.array([np.interp(k,columns,row) for row in plain])
            correction=plain[:,0]-np.array([np.interp(east[0],columns,row) for row in plain])
            weight=max(0.,1-(k-east[0]))
            base[:,j]=np.interp(t,[0,1,2],val+correction*weight)
        base=base.astype(np.float32)
        subframe=dict(frame,W=len(east),lon_w=frame['lon_w']+terrace_col*frame['dlon_deg'])
        edge=np.zeros(base.shape,bool);edge[[0,-1],:]=True;edge[:,[0,-1]]=True
        port=np.zeros(base.shape,bool);port[:,-1]=True
        settings=dict(form=LEVEL_PLAIN_FORM,raise_relief_factor=2.,max_lower_m=1.55*targets['relief_1km_mw_m'])
        texture,_,result=plains.carve_reference_district_network_first_form(
            base,np.zeros_like(edge),edge,port,targets,metric_frame=subframe,spacing_m=50.,
            seed=20261119+Y0*8192+X0,enabled=True,taper_m=1000.,construction=settings)
        need(result['component_drainage_pass'] and np.array_equal(texture[:,-1],base[:,-1]),'Lost plain eastward handoff')
        # The regional grade already accounts for part of the registered local relief.
        # Attenuate only the carved residual. Keep the original seed and all boundary heights.
        core=np.zeros((h,w),dtype=bool)
        core[21:-21,terrace_col+21:-21]=True
        residual=texture.astype(np.float64)-base
        ranges=scalars['referee_ranges']
        plainvalid=np.ones(base.shape,dtype=bool)
        def drain_surface(scale):
            mixed=base+residual*scale
            return _priority_flood(mixed,plainvalid,1.e-8)
        def plain_metrics(scale):
            full=np.full((h,w),np.nan)
            full[:,terrace_col:]=drain_surface(scale)
            return {k:v for k,v in generated_metric_summary(full,core,frame)['metrics'].items() if k in ranges}
        base_metrics=plain_metrics(0.)
        original_metrics=plain_metrics(1.)
        upper=ranges['relief_1km_mw_m'][1]
        share=1.
        if original_metrics['relief_1km_mw_m']>upper and base_metrics['relief_1km_mw_m']<=upper:
            lo,hi=0.,1.
            for _ in range(10):
                trial=(lo+hi)/2
                if plain_metrics(trial)['relief_1km_mw_m']<=upper:
                    lo=trial
                else:
                    hi=trial
            share=lo
        texture=drain_surface(share)
        changes=texture-(base+residual*share)
        need(np.array_equal(texture[edge],base[edge]),'Plain boundary changed during raw drainage repair')
        terrain=np.full((h,w),np.nan)
        bank=np.where((c>.5)&(np.arange(w)<terrace_col))[0]
        s=(c[bank]-.5)/(east[0]-.5)
        shape=s*s*(3-2*s)
        terrain[:,bank]=water[:,None]+(texture[:,0]-water)[:,None]*shape
        terrain[:,terrace_col:]=texture
        wetfrac=np.where(wet,head[:,None],np.nan)
        stage=wetfrac*lake
        streambed=np.where(wet,water[:,None]-(water-floor)[:,None]*(1-np.minimum(c*2,1.)**2),np.nan)
        # For a changed source datum, terrain_m = saved terrain + (new_head - built_head)*sensitivity.
        # The dry crest and the broad plain stay on their terrestrial datum.
        sensitivity=np.where(dry,0.,np.nan)
        sensitivity[:,bank]=head[:,None]*(1-shape)
        signed_plain=np.where(dry,terrain,np.nan)
        need(np.array_equal(np.isfinite(terrain),dry) and np.all(streambed[wet]<stage[wet]),'Invalid bank or hydraulic classes')
        # An explicit external dry recipient is the next native sample to the east.
        x_next=int(np.floor(X0+c[-1]))+1
        step_y=frame['dlat_deg']*sy
        step_x=frame['dlon_deg']*sx
        local_lat=lat[0]-(np.arange(regional.shape[0])+CROP[0]-Y0)*step_y
        native_pitch_x=planet.KM_PER_DEG*step_x*np.cos(np.radians(local_lat))
        exits=[]
        for i in range(h):
            p=(native_rows[i]-CROP[0],x_next-CROP[1])
            exits.append(handoff(regional,cls,p,float(terrain[i,-1]),native_water,step_y*planet.KM_PER_DEG,native_pitch_x))
        areas=dict(land_cells=int(dry.sum()),river_cells=int(wet.sum()),bank_cells=int(len(bank)*h))
        state=dict(schema='lp-inland-bank-height-v1',block='24/74',frame=frame,native_bbox=box,source_sha256=sources,code_sha256=code,
                   source_lake_stage_m=lake,bank_crest_col=terrace_col,joined_row=sy,ordinary_plain_start_col=terrace_col,
                   original_plain_metrics=original_metrics,regional_plain_metrics=base_metrics,plain_texture_share=share,
                   post_blend_drainage_raised_cells=int(np.sum(changes>0.)),post_blend_maximum_raise_m=float(changes.max()),
                   water_grade_fractions=[r['stage_fraction'] for r in nodes],downstream_fraction=plan['downstream_stage_fraction'],
                   source_yx=[Y0,X0],next_downstream_yx=[2335,X0],signed_water_nodes=[[2332,7104],[2333,7104],[2334,7104]],
                   local_floor_raw_m=[float(raw[i]) for i in (0,sy,2*sy)],
                   monotone_floor_m=[float(floor[i]) for i in (0,sy,2*sy)],eastern_handoffs_by_row=exits,
                   support=areas,shoreline_basis='shared native wet/dry face',floor_basis='local eastern plain minus 30 m, descending on the signed channel grade',
                   sensitivity='Recompute water as stage_fraction times the new source head. Add land_stage_sensitivity times the head change to dry heights. Rebuild bed with the saved local plain and cumulative downward grade.',
                   native_handoff_basis='Each dry eastern exit continues on the native regional surface to mapped marine water or drawn river.')
        fields=dict(land_height_m=signed_plain,water_surface_m=stage,channel_bed_m=streambed,stage_fraction=wetfrac,
                    land_stage_sensitivity=sensitivity,latitude=lat,longitude=lon,native_y=native_rows,native_x=native_cols,
                    local_plain_m=lip,crest_height_m=texture[:,0],river_floor_m=floor)
        with io.BytesIO() as buf:
            np.savez_compressed(buf,**fields)
            store.commit(buf.getvalue(),state)
        return state
