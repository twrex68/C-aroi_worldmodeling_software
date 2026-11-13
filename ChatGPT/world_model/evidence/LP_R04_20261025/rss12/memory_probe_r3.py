import traceback
try:
    """Analytical-fixture live-array audit, never a full-size terrain candidate.
    
    REUSE CHECK: inspect_carrand_northern_driver_budget_v1.py deduplicates ndarray
    backing stores through Python tracing. Apply that method to the existing carver
    fixture, installed plains v140, noise v1 and descriptor framework. Hidden
    native workspace and line-expression temporaries are explicitly unmeasured.
    """
    from pathlib import Path
    import argparse,hashlib,json,sys,time
    import numpy as np
    import l3_plains_stage_v140 as P
    import cearoi_metric_v1 as M
    import cearoi_noise_v1 as NZ
    from world_model import district_descriptors_v4 as D
    from world_model.tests.test_district_carver import fixture
    
    R=Path(__file__).resolve().parents[4]
    ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);a=ap.parse_args();a.out.mkdir(exist_ok=False)
    files={str(Path(m.__file__).resolve()) for m in (P,NZ,D)}
    files.add(str(Path(P.__file__).with_name('l3_plains_stage_v139.py').resolve()))
    samples=[];current=None;retained={}
    
    def trace(frame,event,arg):
        if event not in ('line','return') or frame.f_code.co_filename not in files:return trace
        roots={};labels={};visited=set()
        def collect(value,label,depth=0):
            if isinstance(value,np.ndarray):
                root=value
                while isinstance(root.base,np.ndarray):root=root.base
                roots[id(root)]=root;labels.setdefault(id(root),[]).append(label)
            elif depth<3 and isinstance(value,(dict,list,tuple)) and id(value) not in visited:
                visited.add(id(value))
                for key,item in (value.items() if isinstance(value,dict) else enumerate(value)):
                    collect(item,label+'.'+str(key),depth+1)
        collect(retained,'adapter_retained')
        cursor=frame
        while cursor:
            if cursor.f_code.co_filename in files:
                for name,value in cursor.f_locals.items():collect(value,cursor.f_code.co_name+'.'+name)
            cursor=cursor.f_back
        if event=='return':collect(arg,'return')
        total=sum(v.nbytes for v in roots.values())
        if total>current['peak_visible_array_bytes']:
            current.update(peak_visible_array_bytes=total,function=frame.f_code.co_name,line=frame.f_lineno,
                arrays=[dict(names=labels[k],shape=list(v.shape),dtype=v.dtype.str,bytes=v.nbytes) for k,v in roots.items()])
        return trace
    
    for n in (121,181):
        z,authored,context,ports=fixture(n);fixed=authored|context
        frame=dict(H=n,W=n,lat_n=40.,lon_w=84.,dlat_deg=49.99995/(M.KM_PER_DEG*1000),
            dlon_deg=float(49.2/(M.KM_PER_DEG*1000*np.cos(np.radians(40.)))))
        targets=dict(slope_p50_deg=2.,slope_p90_deg=5.,relief_1km_mw_m=5.,structure_hurst=.6)
        current=dict(shape=[n,n],cells=z.size,peak_visible_array_bytes=0)
        retained=dict(baseline=z,authored=authored,context=context,ports=ports,fixed=fixed)
        started=time.perf_counter();previous=sys.gettrace();sys.settrace(trace)
        try:
            initial_result,stages,generation=P.carve_reference_district_feasible(z,authored,context,ports,targets,
                metric_frame=frame,enabled=True,seed=9,taper_m=1000.)
            retained.update(stages=stages,legacy_result=initial_result)
            final,repair_stages,repair=P.repair_district_connectivity(stages['carved_m'],fixed,ports,
                metric_frame=frame,enabled=True,floor_m=stages['feasibility_floor_m'],max_cut_m=20.,
                max_breach_m=2000.,minimum_grade=.002,valley_slope_deg=8.)
            retained.update(repair_stages=repair_stages,final=final)
            mask=P.district_control_distance(authored,context,frame)>=1000.;retained['measurement_mask']=mask
            summaries={name:D.generated_metric_summary(field,mask,frame) for name,field in
                (('initial',stages['initial_m']),('carved',stages['carved_m']),('final',final))}
        finally:sys.settrace(previous)
        assert np.array_equal(final[fixed],z[fixed]) and np.all(final<=stages['carved_m'])
        assert all(x['complete_contributor_support'] for x in summaries.values())
        current.update(seconds_with_tracing_and_compilation=time.perf_counter()-started,
            visible_bytes_per_cell=current['peak_visible_array_bytes']/z.size,
            repair_passes=len(repair['passes']),alternate_ports=len(repair['alternate_ports']),
            raw_interior_terminals=repair['raw_interior_terminals'])
        samples.append(current)
    real_cells=11864181;coefficient=max(x['visible_bytes_per_cell'] for x in samples)
    report=dict(schema='carver-array-liveness-diagnostic-v1',samples=samples,real_frame_cells=real_cells,
        linear_visible_array_planning_bytes=int(np.ceil(coefficient*real_cells)),
        measured_full_size_peak=False,complete_memory_upper_bound=False,production_guard_relaxed=False,
        terrain_candidate_saved=False,layouts=0,
        exclusions=['Native compiled-kernel scratch','cKDTree internal storage','NumPy expression temporaries between line events',
            'Different channel density, pit population or trace counts in real terrain','Interpreter/compiler workspace','Publication and metadata storage'],
        code={str(Path(m.__file__).relative_to(R).as_posix()):hashlib.sha256(Path(m.__file__).read_bytes()).hexdigest() for m in (P,NZ,D)})
    (a.out/'MEMORY.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in report.items() if k!='samples'},indent=2))
    
except BaseException:
    import sys
    from pathlib import Path
    log=Path(sys.argv[sys.argv.index('--out')+1])/'FAILURE.txt'
    log.parent.mkdir(parents=True,exist_ok=True)
    log.write_text(traceback.format_exc(),encoding='utf-8')
    raise
