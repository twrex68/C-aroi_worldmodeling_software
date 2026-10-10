"""Native source-boundary pilot, not a full terrain or erosion run."""
from pathlib import Path
import ast
import io
import json
import numpy as np
from scipy import ndimage as ndi
from PIL import Image,ImageDraw,ImageFont
import carrand_source_support_v2 as carry
import inspect_carrand_source_support_v1 as inspect_source
import survey_carrand_relief_v1 as survey
import inventory_carrand_v4 as inv
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json
from world_model.checkpoint import CheckpointStore
from world_model.completion import canonical_bytes
import hashlib
PROFILE=PKG/'profiles/carrand_source_carry_v3.json'


_STATEMENTS={}


def statement(path,needle,namespace):
    key=(str(path),needle)
    if key not in _STATEMENTS:
        source=path.read_text(encoding='utf-8');tree=ast.parse(source);lines=source.splitlines()
        if needle in ('pre[m1]','pre[mi]','z[protF]'):
            nodes=[n for n in ast.walk(tree) if isinstance(n,ast.Assign) and any(ast.unparse(t)==needle for t in n.targets)]
        else:
            nodes=[n for n in ast.walk(tree) if isinstance(n,ast.Assign) and needle in ''.join(lines[n.lineno-1:n.end_lineno])]
        if len(nodes)!=1:raise ValueError('Ambiguous source boundary '+needle)
        _STATEMENTS[key]=compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec')
    exec(_STATEMENTS[key],namespace)


def worker(report):
    cfg=load_json(PROFILE);inputs=cfg['inputs'];p=lambda k:ROOT/inputs[k]['path']
    for k,v in inputs.items():
        if file_identity(p(k))['sha256']!=v['sha256']:raise ValueError('Input '+k)
    inspected=load_json(p('inspection'));control=load_json(p('control'));candidates=load_json(p('candidates'))
    paths={v['original']['path'].rsplit('/',1)[-1]:ROOT/v['candidate']['path'] for v in candidates['producers']}
    for row in candidates['producers']:
        for key in ('original','candidate'):
            if file_identity(ROOT/row[key]['path'])['sha256']!=row[key]['sha256']:raise ValueError('Producer identity')
    with np.load(p('scaffold'),allow_pickle=False) as a:data={k:a[k] for k in a.files}
    with np.load(p('crop'),allow_pickle=False) as a:cls=a['cls'];land=a['land_final']
    with np.load(p('mask'),allow_pickle=False) as a:water=a['water_feature_id']
    bbox=[1120,3424,2100,4860];y0,y1,x0,x1=bbox;h,w=cls.shape
    upl=inspect_source.member_crops(p('field'),'upl_type',[bbox])[0]
    extra=inspect_source.member_crops(p('field'),'lem_extra',[bbox])[0]
    features=(upl>0)|extra|np.isin(cls,(4,5,6))
    dry=(land==1)&~np.isin(cls,(0,1,2,3))&(water==0)
    passive=dry&(cls==12)&~features
    zref=survey.read_crop(p('reference'),bbox)
    q=control['parameters']['coarse_step_native_cells']
    valid=passive[::q,::q].astype(float)
    weight=ndi.gaussian_filter(valid,3,mode='nearest')
    oldbase=ndi.gaussian_filter(zref[::q,::q].astype(float)*valid,3,mode='nearest')/np.maximum(weight,1e-9)
    known=weight>.01
    _,nearest=ndi.distance_transform_edt(~known,return_indices=True)
    oldbase=oldbase[tuple(nearest)].astype(np.float32);del nearest,zref,upl,extra
    raised=np.zeros(cls.shape,bool);a=np.load(p('raise_mask'),allow_pickle=False);raised[30:,:]=a[:,12:2772];del a
    # A 32-cell transition only needs a 33-cell halo; never allocate a full
    # native-grid EDT and its large internal nearest-index arrays.
    blend=np.zeros(raised.shape,np.float32)
    for by in range(0,h,256):
        for bx in range(0,w,256):
            ey=min(by+256,h);ex=min(bx+256,w)
            ay=max(0,by-33);ax=max(0,bx-33);cy=min(h,ey+33);cx=min(w,ex+33)
            patch=raised[ay:cy,ax:cx]
            if patch.all():continue
            if not patch.any():blend[by:ey,bx:ex]=33;continue
            local=ndi.distance_transform_edt(~patch)
            blend[by:ey,bx:ex]=np.minimum(local[by-ay:ey-ay,bx-ax:ex-ax],33)
    blend*=1/32;np.subtract(1,blend,out=blend);np.clip(blend,0,1,out=blend)
    blend=blend*blend*(3-2*blend)
    removed=np.zeros(cls.shape,bool)
    with np.load(p('outlet_patch'),allow_pickle=False) as a:removed[60:1040,1300:2580]=a['remove_artificial_barrier']
    dry &= ~removed
    idx=data['native_plain_index'];codes=data['native_plain_lake_code'];values=data['native_plain_datum_m'].astype(float)
    shores=data['native_shore_index'];order=np.argsort(shores);lookup=np.searchsorted(shores[order],data['native_nearest_shore_index'])
    margin=data['shore_margin_m'][order][lookup].astype(float)
    calibrations=[]
    # R12 means use actual unprotected plain ownership, not class 12 alone.
    for code,rec in enumerate(control['lakes'],1):
        selected=codes==code;genuine=selected&passive.ravel()[idx];L=rec['lake_surface_m']
        if not genuine.any():raise ValueError('No genuine surrounding plain')
        rise=values-L-margin;factor=(35-margin[genuine].mean())/rise[genuine].mean()
        values[selected]=L+margin[selected]+factor*rise[selected]
        calibrations.append(dict(lake=rec['id'],plain_cells=int(genuine.sum()),feature_or_protected_controls=int(selected.sum()-genuine.sum()),
            original_class12_mean_m=float(data['native_plain_datum_m'][genuine].mean(dtype=float)),
            calibrated_genuine_plain_mean_m=float(values[genuine].mean()),required_plain_mean_m=L+35,
            rise_scale=float(factor),source_domain='Historical v20 ownership for this source-boundary pilot; recalibrate against fresh C26 output before production.'))
    signature=hashlib.sha256(canonical_bytes(dict(profile=file_identity(PROFILE),inputs=inputs,candidates=candidates))).hexdigest()
    journal=CheckpointStore(report.parent/'checkpoints',signature,max_blob_bytes=1024*1024,max_entries=8)
    checks={};windows=[];images=[];all_held=True;all_relief=True;all_plain=True;all_water=True;all_pre=True;all_null=True;all_shore=True
    for win in inspected['windows']:
        source=ROOT/win['payload']['path']
        if file_identity(source)!=dict(sha256=win['payload']['sha256'],bytes=win['payload']['bytes']):raise ValueError('Window changed')
        with np.load(source,allow_pickle=False) as a:original={k:a[k] for k in a.files}
        ya,yb,xa,xb=win['bbox'];sl=(slice(ya-y0,yb-y0),slice(xa-x0,xb-x0));shape=original['cls'].shape
        yy,xx=np.meshgrid(np.arange(ya-y0,yb-y0)/q,np.arange(xa-x0,xb-x0)/q,indexing='ij')
        target=ndi.map_coordinates(data['coarse_plain_datum_m'],[yy,xx],order=1,mode='nearest')
        base=ndi.map_coordinates(oldbase,[yy,xx],order=1,mode='nearest')
        inwin=(idx//w>=ya-y0)&(idx//w<yb-y0)&(idx%w>=xa-x0)&(idx%w<xb-x0)
        target[idx[inwin]//w-(ya-y0),idx[inwin]%w-(xa-x0)]=values[inwin]
        wet=original['water_feature_id'];surface=np.zeros(shape,np.float32)
        for code,rec in enumerate(control['lakes'],1):surface[wet==code]=rec['lake_surface_m']
        pack=dict(target_base_m=target.astype(np.float32),baseline_base_m=base.astype(np.float32),
            eligible_land=(dry&(blend>0))[sl],selected_water=np.isin(wet,(1,2,3,4)),water_surface_m=surface,blend_weight=blend[sl].copy())
        minimum=np.full(shape,-np.inf,np.float32)
        near=(shores//w>=ya-y0)&(shores//w<yb-y0)&(shores%w>=xa-x0)&(shores%w<xb-x0)
        minimum[shores[near]//w-(ya-y0),shores[near]%w-(xa-x0)]=data['native_shore_minimum_m'][near]
        pack['minimum_land_height_m']=minimum
        packfile=report.with_name(win['id']+'_support.npz')
        with packfile.open('xb') as f:np.savez_compressed(f,**pack)
        binding=dict(source_field=inputs['field'],scaffold=inputs['scaffold'],window=win['bbox'],scope='source-boundary pilot only')
        manifest=report.with_name(win['id']+'_support.json')
        write_new_json(manifest,dict(schema='carrand-source-window-pack-v1',shape=list(shape),origin_yx=[ya,xa],
            payload=dict(path=packfile.name,**file_identity(packfile)),binding=binding))
        pack=carry.load_pack(manifest,shape,(ya,xa))
        fields={k:v for k,v in original.items() if k not in ('cls','land','water_feature_id','z_reference','native_bbox')}
        unchanged,empty=carry.rebase_stage_c(fields,original['z_reference'],original['cls'])
        all_null &= unchanged is fields and empty=={}
        ns=dict(np=np,CARRAND=carry,carrand_fields=fields,z_rec=original['z_reference'],cls=original['cls'],carrand_support=pack)
        statement(paths['l3_uplift_field_v25.py'],'CARRAND.rebase_stage_c',ns)
        carried=ns['carrand_fields'];meta=ns['carrand_report'];delta=carried['carrand_feature_shift_m'];active=carried['carrand_support_active'];plain=carried['carrand_plain_active']
        for key in fields:
            all_held &= np.array_equal(carried[key][~active],fields[key][~active],equal_nan=True)
        for key in ('u_shape','k_mult','d_mult','acc_crit_km2','upl_type','upl_group','canyon_h','protect','outlets','lem_extra'):
            all_held &= np.array_equal(carried[key],fields[key])
        fm=delta>0;finite=fm&np.isfinite(fields['ceiling'])
        if finite.any():all_relief &= np.max(np.abs((carried['ceiling'][finite].astype(float)-carried['z_start'][finite])-(fields['ceiling'][finite].astype(float)-fields['z_start'][finite])))<.002
        for key,domain in (('upl_peak',fields['upl_type']>0),('upl_mean',fields['upl_type']>0),('lone_target',fields['lone_target']>0)):
            m=fm&domain
            if m.any():all_relief &= np.max(np.abs((carried[key][m]-carried['z_start'][m])-(fields[key][m]-fields['z_start'][m])))<.002
        # Real D assignment at the read boundary, then actual pre-raise formulas.
        env=dict(CARRAND=carry,F=carried,sw=(slice(None),slice(None)),z_rec=original['z_reference'],np=np)
        statement(paths['l3_mountain_lem_v43.py'],'CARRAND.reference_from_field',env)
        expected_plain=(original['z_reference'].astype(float)+pack['blend_weight']*(target-original['z_reference'].astype(float))).astype(np.float32)
        expected_plain[plain]=np.maximum(expected_plain[plain],minimum[plain])
        all_plain &= np.array_equal(env['z_rec'][plain],expected_plain[plain])
        shore=np.isfinite(minimum)
        all_shore &= np.all(carried['z_start'][shore]>=minimum[shore]-.002) and np.all(env['z_rec'][shore]>=minimum[shore]-.002)
        all_water &= np.array_equal(env['z_rec'][pack['selected_water']],surface[pack['selected_water']])
        for kind,needle in ((1,'pre[m1]'),(3,'pre[mi]')):
            mask=(fields['upl_type']==kind)&fm
            if not mask.any():continue
            before=dict(np=np,pre=fields['z_start'].copy(),zs=fields['z_start'],upeak=fields['upl_peak'],m1=mask,mi=mask,q1=np.full(shape,.95),
                UPL_ISL_PRE=.85,ui=np.ones(int(mask.sum())),gi=np.zeros(int(mask.sum()),int),gmax=np.ones(1))
            statement(ROOT/'v3_new_world/modeling/scripts/l3_mountain_lem_v43.py',needle,before)
            after=dict(before,pre=carried['z_start'].copy(),zs=carried['z_start'],upeak=carried['upl_peak'],CARRAND=carry,carrand_feature_shift=delta)
            statement(paths['l3_mountain_lem_v43.py'],needle,after)
            all_pre &= np.max(np.abs(after['pre'][mask]-before['pre'][mask]-delta[mask]))<.002
        # Evaluate F's real seed selection and protected restoration, without
        # claiming to have run its erosion/discharge-dependent middle stages.
        selected=plain&~fields['protect'];env=dict(np=np,from_v13=selected,z13=original['z_reference'],zE=carried['z_start'],wfade=np.full(shape,.25),F=carried,sw=(slice(None),slice(None)),CARRAND=carry)
        statement(paths['l3_plains_stage_v9.py'],'CARRAND.plain_base_from_field',env)
        statement(paths['l3_plains_stage_v9.py'],'np.where(from_v13,',env)
        all_plain &= np.allclose(env['zs'][selected],expected_plain[selected],rtol=0,atol=.0002)
        env.update(z=env['zs'].copy(),protF=fields['protect'])
        statement(paths['l3_plains_stage_v9.py'],'z[protF]',env)
        all_water &= np.array_equal(env['z'][pack['selected_water']],surface[pack['selected_water']])
        buffers=io.BytesIO();np.savez_compressed(buffers,**carried)
        commit=journal.commit(buffers.getvalue(),dict(window=win['id'],native_bbox=win['bbox'],next_window=len(windows)+1,algorithm='stateless-source-boundary-carry',rng_state=None))
        windows.append(dict(id=win['id'],bbox=win['bbox'],summary=meta,checkpoint=commit['sequence'],
            source_payload=win['payload'],support_manifest={'path':manifest.relative_to(ROOT).as_posix(),**file_identity(manifest)}))
        images.append((win['id'],original['z_start'].copy(),carried['z_start'].copy(),wet.copy()))
    checks.update(null_support_exact=bool(all_null),ineligible_cells_and_relative_process_fields_unchanged=bool(all_held),
        feature_relief_headroom_carried=bool(all_relief),plain_source_survives_D_and_F_boundaries=bool(all_plain),
        selected_water_survives_reference_and_protection_restore=bool(all_water),type1_and_type3_pre_raise_carries_full_datum=bool(all_pre),
        genuine_plain_mean_calibration=all(abs(v['calibrated_genuine_plain_mean_m']-v['required_plain_mean_m'])<.01 for v in calibrations),
        five_native_windows_committed=len(journal.recover())==5,
        dry_shore_constraints_preserved=bool(all_shore),
        graded_raise_boundary_support=bool(np.all(blend[raised]==1) and np.any((blend>0)&(blend<1)) and max(np.max(np.abs(np.diff(blend,axis=0))),np.max(np.abs(np.diff(blend,axis=1))))<.05),
        removed_barrier_excluded_from_all_land_support=not np.any((dry&(blend>0))&removed))
    for k,v in inputs.items():
        if file_identity(p(k))['sha256']!=v['sha256']:raise ValueError('Changed input '+k)
    out=report.with_name('CARRAND_SOURCE_CARRY_v3.json')
    write_new_json(out,dict(schema='carrand-source-boundary-proof-v2',inputs=inputs,checks=checks,windows=windows,calibrations=calibrations,
        transition_support=dict(outside_raise_native_cells=32,shape='smoothstep',inside_raise_weight=1,outer_weight=0),
        checkpoint_signature=signature,candidates=candidates,source_boundary_proof_passed=all(checks.values()),full_stages_run=False,
        terrain_ready=False,scope='Actual candidate C/D/F assignments on real native source windows, plus feature headroom and source means. This does not execute erosion, seam evolution, glacial carving, later interiors/integrity or a hydraulic solve.',
        unresolved=['Fresh C26 field and genuine-plain recalibration; the native fixtures use historical v20 field ownership.',
            'Full registered R138 extent, shoreline-sector joins and base/feature transitions; no seamless regional terrain claim.',
            'Production lake identity migration, actual channel/barrier bed realization, local receivers and final shore/mean gates.',
            'Full-stage completion, interruption/recovery and compatible forcing before whole-chain execution.']))
    plate=report.with_name('CARRAND_SOURCE_CARRY_v3.png');render(images,plate)
    write_new_json(report,dict(passed=all(checks.values()),checks=checks,control={'path':out.relative_to(ROOT).as_posix(),**file_identity(out)},
        plate={'path':plate.relative_to(ROOT).as_posix(),**file_identity(plate)},full_stages_run=False,terrain_ready=False))


def render(images,path):
    im=Image.new('RGB',(1660,1120),'white');d=ImageDraw.Draw(im);f=lambda n:ImageFont.truetype('C:/Windows/Fonts/arial.ttf',n);b=lambda n:ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',n)
    d.text((30,25),'Carrand | source-stage carry into real native windows',font=b(30),fill=(25,45,60))
    d.text((30,73),'Initial terrain inputs only. Mountain erosion, final shore joins and channel beds have not been built.',font=f(22),fill=(75,85,93))
    for i,(name,before,after,wet) in enumerate(images):
        x=30+i*326;d.text((x,134),name.replace('_',' ').title(),font=b(21),fill=(25,45,60))
        for k,z in enumerate((before,after)):
            amount=np.clip(z/2200,0,1);low=np.array([225,221,177]);hi=np.array([135,102,83]);rgb=(low*(1-amount[:,:,None])+hi*amount[:,:,None]).astype(np.uint8)
            gy,gx=np.gradient(z.astype(float));shade=np.clip(1-.001*(gx+gy),.65,1.25);rgb=np.clip(rgb*shade[:,:,None],0,255).astype(np.uint8)
            rgb[wet>0]=(70,146,180)
            tile=Image.fromarray(rgb).resize((298,298),Image.Resampling.NEAREST);yy=195+k*390;im.paste(tile,(x,yy))
            d.text((x,yy-30),'Historical source' if k==0 else 'New base carried with relief',font=f(18),fill=(75,85,93))
    for j,line in enumerate(('Five 128 × 128 native-cell windows. Colour uses the same 0–2,200 m scale; source starts are not final terrain heights.',
        'Class-12 uplands retain relief; true plains and protected plain shores use the new datum. The raise edge grades into surrounding land.',
        'Selected lake elevations are carried separately. This plate is engineering evidence for the source input, not new terrain adoption.')):
        d.text((30,947+j*40),line,font=f(20),fill=(55,75,86))
    im.save(path)


if __name__=='__main__':
    candidates=load_json(ROOT/'ChatGPT/model_update_review_20261009/terrain_candidates_v2/CARRAND_SOURCE_CANDIDATES_v2.json')
    sources=[Path(carry.__file__),Path(inspect_source.__file__),Path(survey.__file__),Path(inv.__file__),*[ROOT/r['candidate']['path'] for r in candidates['producers']]]
    raise SystemExit(bounded.run(__file__,PROFILE,worker,extra_sources=sources))
