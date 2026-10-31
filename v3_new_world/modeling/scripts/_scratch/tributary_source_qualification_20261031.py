"""Read-only source support and unknown-class repair qualification.

REUSE CHECK: tributary inventory v3 proves raw upstream completeness. Stage F
v16, source-support v16 and district-loader v2 already define held routes,
passes, masks and district instances. Reuse their actual source/route logic;
extend the retained readback, not a second hydrology implementation. Current
Stage F v17 fixes unknown-class admission while retaining all known recipes.
No output is terrain, a qualified scientific bank, or a shaping admission.
"""
from pathlib import Path
import argparse,contextlib,json,os,sys,time
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
ap=argparse.ArgumentParser()
for k in ('tributary','contract','work','out','cache'):ap.add_argument('--'+k,required=True)
a=ap.parse_args();work=Path(a.work);out=Path(a.out);work.mkdir();out.mkdir()
os.environ['NUMBA_CACHE_DIR']=a.cache
with (work/'launch.log').open('x',encoding='utf-8',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
    try:
        from numba import njit
        import cearoi_erosion_v4 as E
        import cearoi_s12_sheet_geom_v1 as S
        import cearoi_provenance_v1 as PV
        import cearoi_districts_loader_v2 as D
        import cearoi_carve_families_v2 as CF0
        import cearoi_carve_families_v3 as CF
        import l3_plains_stage_v16 as F0
        import l3_plains_stage_v17 as F
        import l3_source_support_v16 as N
        checks=[]
        for k in CF0.CLASS_RECIPE:assert CF.recipe_for(k)==CF0.recipe_for(k)
        checks.append('all_17_known_recipes_equal_including_explicit_neutral_zero')
        for bad in (-1,17,100,6.5,'6',True,None):
            try:CF.recipe_for(bad)
            except ValueError:pass
            else:raise AssertionError(('unknown recipe accepted',bad))
        dd=np.tile(np.arange(17,dtype=np.int16),(34,2));cc=np.full(dd.shape,12,np.uint8);pp=np.zeros(dd.shape,bool)
        old=F0.recipe_fields(dd,cc,pp);new=F.recipe_fields(dd,cc,pp)
        assert all(np.array_equal(old[0][k],new[0][k]) for k in old[0]) and all(np.array_equal(x,y) for x,y in zip(old[1:],new[1:]))
        checks.append('actual_recipe_fields_known_grid_bit_exact')
        for bad in (-1,17):
            invalid=dd.copy();invalid[0,0]=bad
            try:F.recipe_fields(invalid,cc,pp)
            except ValueError:pass
            else:raise AssertionError('invalid LUT index accepted')
        try:F.main()
        except RuntimeError as e:assert 'EARTH REFERENCE HOLD' in str(e)
        else:raise AssertionError('unqualified producer entry accepted')
        checks.append('unknown_negative_out_of_range_and_current_direct_main_refused')
        tp=Path(a.tributary);tr=json.loads((tp/'TRIBUTARY.json').read_text(encoding='utf-8'))
        assert PV.sha256(tp/'native_support.npz')==tr['payload_sha256']
        for p,h in tr['source_hashes'].items():assert PV.sha256(Path(p))==h
        payload=np.load(tp/'native_support.npz');basin=payload['basin'];y0,y1,x0,x1=tr['native_support_bbox'];sw=np.s_[y0:y1,x0:x1]
        cfg=json.loads(Path(a.contract).read_text(encoding='utf-8'));cmd=next(r['command'] for r in cfg['stages'] if r['stage']=='stageF')
        arg=lambda k:cmd[cmd.index(k)+1]
        slug=arg('--slug');field=Path(arg('--field'))/(slug+'_uplift_field.npz');lem=Path(arg('--lem'))
        source=Path(arg('--glacial'))/(slug+'_glacial.npy');z=np.load(source,mmap_mode='r');h,w=z.shape
        with np.load(field) as f:
            water=np.isin(f['source_cls'],(0,1,2))|f['source_selected_water']
            sources=f['source_valley_active']|f['outlets']
        geometry=S.sheet_geom(slug,h,w);geom=geometry.geom_grid(np.arange(h),np.arange(w))
        # Same route-support implementation, memory-only compilation avoids new disk cache paths.
        E.steepest_receivers=njit(cache=False)(E.steepest_receivers.py_func)
        support,route_report=N.source_route_support(z,water,sources,geom)
        del geom,water,sources
        route_mask=support[sw].copy();del support
        district=D.load_districts(slug,purpose='terrain')
        instances=F.blocks_to_px(district['instance'],h,w)[sw]
        ids=np.unique(instances[basin]);assert np.all(ids>0)
        records=[r for r in district['records'] if int(r['district_instance_id'].split('-E')[-1]) in ids]
        assert len(records)==len(ids) and all(r['class_id']=='D09' for r in records)
        held=payload['held'].copy()|route_mask;passmask=np.zeros(basin.shape,bool);extra={}
        routes=lem/'pass_routes_v19.json';frame=lem/'pass_frame_v19.npz'
        if routes.exists():
            extra[str(routes)]=PV.sha256(routes)
            for r in json.loads(routes.read_text(encoding='utf-8')):
                yy,xx=np.broadcast_arrays(np.asarray(r['y']),np.asarray(r['x']));good=(yy>=y0)&(yy<y1)&(xx>=x0)&(xx<x1)
                passmask[yy[good]-y0,xx[good]-x0]=True
        if frame.exists():
            extra[str(frame)]=PV.sha256(frame)
            with np.load(frame) as f:passmask|=f['crest'][sw]|f['released'][sw]
        held|=passmask
        l8=F.RF/f'l8_routing_20260924_v16_p2d_{slug}'/f'{slug}_l8.npz'
        with np.load(l8) as f:runoff=f['runoff_mm_yr'][sw]
        extra[str(l8)]=PV.sha256(l8)
        with (out/'source_support.npz').open('xb') as f:
            np.savez_compressed(f,basin=basin,held=held,route_support=route_mask,pass_support=passmask,instance=instances,runoff_mm_yr=runoff,origin_yx=[y0,x0]);f.flush();os.fsync(f.fileno())
        rec={'status':'READ_ONLY_SOURCE_SUPPORT_NOT_SHAPING_ADMISSION','checks':checks,'district_records':records,
             'basin_cells':int(basin.sum()),'route_support_in_basin':int((basin&route_mask).sum()),
             'pass_support_in_basin':int((basin&passmask).sum()),'held_in_basin':int((held&basin).sum()),
             'runoff_mm_yr_min_max':[float(np.nanmin(runoff[basin])),float(np.nanmax(runoff[basin]))],
             'full_frame_source_route_report':route_report,'additional_sources':extra,
             'input_hashes':tr['source_hashes'],'tributary_sha256':PV.sha256(tp/'TRIBUTARY.json'),
             'payload_sha256':PV.sha256(out/'source_support.npz'),'script_sha256':PV.sha256(Path(__file__)),
             'remaining':['typed geological/process subclass and qualified banks','fine-grid immutable interface and solver support','actual source-conditioned shaping and complete producer lifecycle']}
        (out/'QUALIFICATION.json').write_text(json.dumps(rec,indent=2),encoding='utf-8')
        print(json.dumps({k:rec[k] for k in ('checks','basin_cells','route_support_in_basin','pass_support_in_basin','held_in_basin','runoff_mm_yr_min_max')}))
    except BaseException:
        import traceback;traceback.print_exc();raise
