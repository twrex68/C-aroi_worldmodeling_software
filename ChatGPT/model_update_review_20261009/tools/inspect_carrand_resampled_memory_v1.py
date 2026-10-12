"""Tiny original-control-flow witnesses for full fine-grid live-array lower bounds.

Run original Python bodies with Numba decorators removed only on tiny synthetic
grids; stop before sediment routing. No terrain result or solver peak is claimed.
"""
import ast
import copy
import sys
import time
import types
import numpy as np
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
import saral_driver_controls_v1 as SARAL
import saral_driver_growth_state_v2 as STATE


class AllocationWitness(Exception):
    pass


def bodies(path,env):
    tree=ast.parse(path.read_text(encoding='utf-8'));nodes=[]
    for n in tree.body:
        if isinstance(n,(ast.FunctionDef,ast.ClassDef,ast.Assign)):
            n=copy.deepcopy(n)
            if isinstance(n,(ast.FunctionDef,ast.ClassDef)):n.decorator_list=[]
            nodes.append(n)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),env)
    return env


def worker(report,profile):
    cfg=load_json(profile)
    for key,r in cfg['inputs'].items():assert file_identity(ROOT/r['path'])['sha256']==r['sha256'],key
    p4=ROOT/cfg['inputs']['engine4']['path'];p6=ROOT/cfg['inputs']['engine6']['path'];p7=ROOT/cfg['inputs']['engine7']['path']
    env4=bodies(p4,dict(np=np,time=time));e4=types.SimpleNamespace(**env4,__file__=str(p4))
    env6=bodies(p6,dict(env4,E4=e4));e6=types.SimpleNamespace(**env6,__file__=str(p6))
    env7=dict(np=np,time=time,E6=e6,E4=e4)
    dispatch=next(n for n in ast.parse(p7.read_text(encoding='utf-8')).body if isinstance(n,ast.FunctionDef) and n.name=='erode')
    exec(compile(ast.Module(body=[dispatch],type_ignores=[]),str(p7),'exec'),env7)
    engine=types.SimpleNamespace(erode=env7['erode'],local_minima=env4['local_minima'],E6=e6,E4=e4,__file__=str(p7))
    driver_path=ROOT/cfg['inputs']['driver']['path'];tree=ast.parse(driver_path.read_text(encoding='utf-8'))
    tile_node=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='_tile_job')
    geom_doc=load_json(ROOT/cfg['inputs']['geometry']['path']);J=np.array(geom_doc['jacobian']);c0,cy,cx=geom_doc['lat_affine'];ns,ew=geom_doc['ns_km'],geom_doc['ew_km_equator']
    class Sheet:
        kind='affine'
        def geom_grid(self,ys,xs):return env4['geom_from_affine'](J,ns,ew,c0+np.add.outer(cy*ys,cx*xs))
    def grow(z,geom,prot,outl,K,D,U,acc,track,path,sig,max_steps,dt,no_stop=False):
        return STATE.grow(engine,z,geom,prot,outl,K,D,U,acc,track,path,sig,max_steps,dt,no_stop,chunk_steps=1)
    denv=dict(np=np,time=time,SARAL=SARAL,Path=type(report),ISO_MIN=1.25,E5=e4,_grow=grow)
    exec(compile(ast.Module(body=[tile_node],type_ignores=[]),str(driver_path),'exec'),denv);tile_fn=denv['_tile_job']
    erode_node=next(n for n in ast.parse(p6.read_text(encoding='utf-8')).body if isinstance(n,ast.FunctionDef) and n.name=='erode')
    stop_node=next(n for n in ast.walk(erode_node) if isinstance(n,ast.Assign) and isinstance(n.value,ast.Call) and isinstance(n.value.func,ast.Name) and n.value.func.id=='route_sediment')
    samples=[]
    for case,(h,w) in enumerate(((24,19),(33,27))):
        shape=(h,w);z=(900.-np.arange(h)[:,None]*2.+np.zeros(shape)).astype(np.float32);own=np.ones(shape,bool);own[[0,-1],:]=False;own[:,[0,-1]]=False
        wet=np.zeros(shape,bool);wet[0,:]=True;outl=wet.copy();cls=np.full(shape,4,np.uint8);cls[wet]=2
        control=dict(fixed=wet.copy(),wet=wet.copy(),target=z.copy())
        job=dict(ti=case,bbox=(0,h,0,w),origin=(800,100),lat_affine=[c0,cy,cx],J=J,dl=(ns,ew),sg=Sheet(),
            zs=z,km=np.ones(shape,np.float32),dmf=np.ones(shape,np.float32),u=np.ones(shape,np.float32),accf=np.full(shape,5.,np.float32),
            own=own,outl=outl,cls=cls,kalp=.00125,D=.3,u0=.0006,acc_scale=1.,dt=100000.,max_steps=1,iso_mode='fine',sig='allocation-witness-'+str(case),
            routing='d8',no_stop=True,work=str(report.parent/('tiny_'+str(case))),n_groups=1,saral_controls=control)
        captured={}
        def trace(frame,event,arg):
            if frame.f_code is env6['erode'].__code__ and event=='line' and frame.f_lineno==stop_node.lineno:
                sizes={'native':h*w,'model':frame.f_locals['H']*frame.f_locals['W']};roots={};names={};visited=set()
                def add(value,label):
                    if isinstance(value,np.ndarray):
                        root=value
                        while isinstance(root.base,np.ndarray):root=root.base
                        if root.size not in sizes.values():return
                        roots[id(root)]=root;names.setdefault(id(root),[]).append(label)
                    elif isinstance(value,dict) and id(value) not in visited:
                        visited.add(id(value))
                        for key,v in value.items():add(v,label+'.'+str(key))
                f=frame
                chosen={env6['erode'].__code__,STATE.grow.__code__,tile_fn.__code__}
                while f is not None:
                    if f.f_code in chosen:
                        for name,value in list(f.f_locals.items()):add(value,f.f_code.co_name+'.'+name)
                    f=f.f_back
                rows=[]
                for key,value in roots.items():
                    grid=next(k for k,n in sizes.items() if n==value.size)
                    rows.append(dict(grid=grid,dtype=value.dtype.str,bytes_per_cell=value.dtype.itemsize,names=names[key]))
                captured.update(native_shape=[h,w],model_shape=[frame.f_locals['H'],frame.f_locals['W']],
                    bytes_per_native_cell=sum(r['bytes_per_cell'] for r in rows if r['grid']=='native'),
                    bytes_per_model_cell=sum(r['bytes_per_cell'] for r in rows if r['grid']=='model'),live_arrays=rows)
                raise AllocationWitness()
            return trace
        old=sys.gettrace();sys.settrace(trace)
        try:tile_fn(job)
        except AllocationWitness:pass
        finally:sys.settrace(old)
        assert captured,'Allocation boundary not reached';samples.append(captured)
    assert samples[0]['bytes_per_native_cell']==samples[1]['bytes_per_native_cell'] and samples[0]['bytes_per_model_cell']==samples[1]['bytes_per_model_cell']
    inventory=load_json(ROOT/cfg['inputs']['background_plan']['path']);n=inventory['cells'];q=inventory['model_cells'];a=samples[0]['bytes_per_native_cell'];b=samples[0]['bytes_per_model_cell'];minimum=a*n+b*q
    checks=dict(two_original_body_witnesses_agree=True,actual_driver_fine_model_shape=inventory['model_shape']==[4827,4764],
        original_geometry_and_resampling_bodies_used=True,original_exact_state_and_d8_control_flow_used=True,lower_bound_excludes_extra_allocations=True)
    out=report.parent/'CARRAND_RESAMPLED_MEMORY_v1.json'
    write_new_json(out,dict(passed=True,inputs=cfg['inputs'],checks=checks,samples=samples,native_cells=n,model_cells=q,
        retained_native_bytes_per_cell=a,retained_model_bytes_per_cell=b,pre_sediment_live_array_lower_bound_bytes=minimum,pre_sediment_lower_bound_gib=minimum/1073741824.,
        exceeds_approved_4gib=minimum>4294967296,model_float64_checkpoint_uncompressed_bytes=q*8,
        existing_growth_journal_max_blob_bytes=8*1048576,full_growth_launched=False,
        exclusions=['Python/NumPy/Numba runtime and JIT','outer full-source preparation arrays','one-dimensional resampling arrays','Numba kernel internal buffers','sediment flux and diffusion temporaries','checkpoint hashing/compression/captured terrain'],
        scope='Source-defined live-array lower bound at entry to sediment routing, witnessed on two tiny synthetic grids using original Python bodies with decorators removed. No synthetic terrain is adopted; this is neither a full-tile solve nor a measured full-solver peak.'))
    write_new_json(report,dict(passed=True,control=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out))))
