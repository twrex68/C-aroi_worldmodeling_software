"""Exact resumable state for the actual driver's unwrapped drain-mode growth.

Retain every published engine float64 checkpoint in an immutable signed journal, including the original pit baseline and full
rounded crest history. Preserve the driver's existing convergence rule. An
incompatible or damaged checkpoint is an error, never a silent fresh run.
"""
import hashlib,json,io,sys,platform
import importlib.metadata
from pathlib import Path
import numpy as np
import saral_driver_growth_state_v2 as legacy
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from world_model.checkpoint import CheckpointStore
from world_model.safe_io import file_identity

def _digest(sig,start,args,max_steps,no_stop):
    h=hashlib.sha256(str((sig,max_steps,no_stop,'saral-driver-state-v2')).encode())
    def add(v):
        if isinstance(v,dict):
            for k in sorted(v):h.update(k.encode());add(v[k])
        elif isinstance(v,np.ndarray):
            a=np.ascontiguousarray(v);h.update(str((a.shape,a.dtype.str)).encode());h.update(a.tobytes())
        else:h.update(repr(v).encode())
    add(start);add(args)
    return h.hexdigest()

def _store(path,signature,max_blob_bytes):
    return CheckpointStore(Path(path).with_suffix('.journal'),signature,max_blob_bytes=max_blob_bytes,max_entries=256)


def _save(path,z,pits,hist,records,sig,done,stopped,report,max_blob_bytes):
    stream=io.BytesIO()
    np.savez_compressed(stream,z64=z,initial_pits=pits,hist=np.asarray(hist,float),records=np.array(json.dumps(records,sort_keys=True)),sig=np.array(sig),done=np.array(done),stopped=np.array(-1 if stopped is None else stopped),report=np.array(json.dumps(report,sort_keys=True)))
    store=_store(path,sig,max_blob_bytes)
    previous=store.recover()
    if previous and previous[-1]['state']['done']>=done:raise ValueError('Immutable growth journal cannot replace or repeat a step')
    store.commit(stream.getvalue(),dict(schema='saral-driver-state-v2',done=done,shape=list(z.shape),dtype='float64',stopped=stopped))


def _implementation(engine,signature,chunk_steps):
    sources=[Path(__file__),Path(engine.__file__)]
    for name in ('E6','E4'):
        module=getattr(engine,name,None)
        if module is not None:sources.append(Path(module.__file__))
    digest=dict(algorithm=signature,chunk_steps=chunk_steps,sources={p.name:file_identity(p)['sha256'] for p in sources},python=sys.version,platform=sys.platform,machine=platform.machine(),numpy=np.__version__,scipy=importlib.metadata.version('scipy'),numba=importlib.metadata.version('numba'))
    return hashlib.sha256(json.dumps(digest,sort_keys=True).encode()).hexdigest()


def grow(engine,z_in,geom,prot,outl,K,D,U,acc,track,path,sig,max_steps,dt,no_stop=False,*,routing='d8',chunk_steps=25,pause_after_steps=None,checkpoint_max_blob_bytes=8*1048576,bed_floor=None):
    if type(checkpoint_max_blob_bytes) is not int or not 8*1048576 <= checkpoint_max_blob_bytes <= 126*1048576:raise ValueError('Checkpoint blob must fit the explicit 128 MiB output policy with metadata reserve')
    if checkpoint_max_blob_bytes == 8*1048576 and bed_floor is None:
        return legacy.grow(engine,z_in,geom,prot,outl,K,D,U,acc,track,path,sig,max_steps,dt,no_stop,routing=routing,chunk_steps=chunk_steps,pause_after_steps=pause_after_steps)
    if routing not in ('d8','dinf') or chunk_steps<1 or max_steps<1:raise ValueError('Unsupported growth state policy')
    args=dict(geom=geom,protect=prot,outlets=outl,params=dict(K=K,D=D,dt=dt,denude_sigma_px=0.),fill_mode='drain',uplift=U,acc_crit_km2=acc,track_mask=track,routing=routing)
    if bed_floor is not None:args['bed_floor']=np.asarray(bed_floor,np.float64)
    signature=_implementation(engine,_digest((sig,'blob_limit',checkpoint_max_blob_bytes),z_in,args,max_steps,no_stop),chunk_steps)
    z=np.asarray(z_in,np.float64).copy();pits=engine.local_minima(z,False).astype(bool)&~outl.astype(bool)
    hist=[];records=[];done=0;stopped=None;last={};resumed=False
    path=Path(path)
    store=_store(path,signature,checkpoint_max_blob_bytes);commits=store.recover()
    if path.exists():raise ValueError('Legacy rolling checkpoint is not an immutable growth journal')
    for previous,current in zip(commits,commits[1:]):
        if not 0<current['state']['done']-previous['state']['done']<=chunk_steps:raise ValueError('Invalid checkpoint progress history')
    if commits:
        last_commit=commits[-1]
        if last_commit['state']['schema']!='saral-driver-state-v2' or last_commit['state']['shape']!=list(z.shape):raise ValueError('Checkpoint metadata does not describe current growth')
        with np.load(store.root/last_commit['blob']['path'],allow_pickle=False) as f:
            if str(f['sig'])!=signature or f['z64'].dtype!=np.float64 or f['z64'].shape!=z.shape:raise ValueError('Incompatible exact-growth checkpoint')
            if not np.array_equal(f['initial_pits'],pits):raise ValueError('Changed original pit baseline')
            z=f['z64'];hist=f['hist'].tolist();done=int(f['done']);stopped=int(f['stopped']);stopped=None if stopped<0 else stopped
            records=json.loads(str(f['records']));last=json.loads(str(f['report']))
        if len(hist)!=done or len(records)!=done or not np.isfinite(z).all() or not 0<=done<=max_steps:raise ValueError('Incomplete exact-growth checkpoint')
        if done!=last_commit['state']['done']:raise ValueError('Checkpoint metadata and array state disagree')
        resumed=True
    while done<max_steps and stopped is None:
        count=min(chunk_steps,max_steps-done)
        if pause_after_steps is not None:
            if pause_after_steps<=done:raise ValueError('Interruption must follow current checkpoint')
            count=min(count,pause_after_steps-done)
        captured={};local=[];base=done
        def capture(step,terrain,record):
            global_step=base+step
            hist.append(float(record.get('crest_p99_m',0.)))
            current=engine.local_minima(terrain,False).astype(bool)&~outl.astype(bool)
            local.append(dict(record,step=global_step,new_interior_pits=int(np.count_nonzero(current&~pits))))
            hit=(not no_stop and global_step>=20 and (hist[-1]-hist[-11])/max(abs(hist[-11]),1.)/10.<.001)
            if step==count or hit:captured.update(z=terrain.copy(),stop=hit)
            return hit
        delivered,last=engine.erode(z,**dict(args,params=dict(args['params'],n_steps=count)),stop=capture)
        if 'z' not in captured or len(local)!=len(last['steps']):raise ValueError('Missing complete end-of-step state')
        z=captured['z'];done+=len(local)
        if not np.array_equal(delivered,z.astype(np.float32)):raise ValueError('Unexpected terminal operator')
        for er,cr in zip(last['steps'],local):
            er={k:v for k,v in er.items() if k not in ('seconds','new_interior_pits')};er.update(cr);records.append(er)
        if captured['stop']:stopped=done
        clean=dict(last);clean['steps']=[]
        _save(path,z,pits,hist,records,signature,done,stopped,clean,checkpoint_max_blob_bytes)
        if pause_after_steps is not None and done==pause_after_steps and stopped is None:
            raise SystemExit(86)
    report=dict(last);report['steps']=records;report['lem']=dict(steps_run=done,stopped_at=stopped)
    report['exact_state']=dict(schema='saral-driver-state-v2',signature=signature,resumed=resumed,chunk_steps=chunk_steps,checkpoint_journal=str(store.root),commits=len(store.recover()),original_pits=int(pits.sum()),done=done,stopped_at=stopped)
    report.setdefault('seconds_warm_step',None)
    return z.astype(np.float32),report
