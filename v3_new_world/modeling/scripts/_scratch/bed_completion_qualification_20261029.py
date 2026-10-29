"""Bounded qualification of the installed same-line source repair; no terrain."""
import ast, hashlib, json, os, time, sys, traceback
from pathlib import Path
import numpy as np
import l3_source_support_v13 as old
import l3_source_support_v14 as new

started=time.perf_counter(); root=Path(__file__).resolve().parents[4]
def failed(kind,value,tb):
    path=root/'ChatGPT/world_model/evidence/LP_R04_20261025/bed_completion_qualification_20261029_q5.failure.json'
    with path.open('x',encoding='utf-8') as f:
        json.dump(dict(status='FAILED',error=''.join(traceback.format_exception(kind,value,tb))),f,indent=2)
        f.flush();os.fsync(f.fileno())
sys.excepthook=failed
cfg_path=root/'ChatGPT/world_model/profiles/lp_verified_native_source_contract_v1.json'
cfg=json.loads(cfg_path.read_text()); profile=root/'ChatGPT/world_model/profiles/lp_stamp_bed_completion_20261029_v4.json'
repair=json.loads(profile.read_text()); repair['project_root']=str(root)
reader=new.VerifiedNativeSource(root,root/cfg['rollout']['path'],cfg['rollout']['sha256'])
with np.load(root/cfg['legacy_inputs']['partition']['path']) as part:
    reference=np.load(root/cfg['legacy_inputs']['reference']['path'],mmap_mode='r')
    completion=new.prepare_stamp_bed_completion(reader,cfg,part,reference,repair)
assert completion['report']['changed_cells']==564112
assert sum(r['changed_cells']>0 for r in completion['report']['rows'])==223
# All inherited helpers except the deliberately extended assembler are identical ASTs.
def defs(module):
    tree=ast.parse(Path(module.__file__).read_text(encoding='utf-8'))
    return {n.name:ast.dump(n,include_attributes=False) for n in tree.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
a,b=defs(old),defs(new)
assert all(a[k]==b[k] for k in a if k!='assemble_verified_native_field')
# Restore the four guarded integration points and compare the assembler AST.
src=Path(new.__file__).read_text(encoding='utf-8')
src=src.replace('work_dir, output_npz, bed_completion=None):','work_dir, output_npz):',1)
src=src.replace('    completion = (prepare_stamp_bed_completion(reader, contract, partition, legacy_reference, bed_completion)\n                  if bed_completion is not None else None)\n','',1)
src=src.replace('            tile = apply_stamp_bed_completion(tile, box, completion)\n','',1)
src=src.replace("                **({'bed_completion': completion['report']} if completion is not None else {}),\n",'',1)
node=next(n for n in ast.parse(src).body if isinstance(n,ast.FunctionDef) and n.name=='assemble_verified_native_field')
assert ast.dump(node,include_attributes=False)==a['assemble_verified_native_field']
names=cfg['native_roles']; priority=cfg['land_priority_roles']; core=cfg['core_fields']
keys=list(dict.fromkeys((*names.values(),*priority.values(),*core)))
plan=json.loads((root/repair['native_plan']['path']).read_text())
groups={t:g['group_number'] for g in plan['groups'] for t in g['tile_ids']}
sample=[]
for item in plan['tiles']:
    y0,y1,x0,x1=item['bbox']; cy,cx=527,4539
    if not (y0<=cy<y1 and x0<=cx<x1): continue
    native,box=reader.read(groups[item['id']],item['id'],keys)
    tile=old.attach_verified_land_priority(old.bind_verified_native_tile(native,names,core),native,priority)
    assert new.apply_stamp_bed_completion(tile,box,None) is tile
    out=new.apply_stamp_bed_completion(tile,box,completion)
    for k in tile:
        assert out[k].dtype==tile[k].dtype,(k,tile[k].dtype,out[k].dtype)
        if k not in ('z_start','ceiling','lone_target'): assert np.array_equal(out[k],tile[k],equal_nan=True)
        else:
            delta=out['source_stamp_bed_completion_m']
            assert out[k][delta==0].tobytes()==tile[k][delta==0].tobytes()
    sample.append(dict(tile=item['id'],changed_cells=int((delta>0).sum()),dtypes={k:str(tile[k].dtype) for k in ('z_start','ceiling','lone_target')}))
assert sample
result=dict(status='SOURCE_REPAIR_QUALIFICATION_PASS',seconds=time.perf_counter()-started,
    disabled_importer_ast_identity=True,disabled_tile_object_identity=True,
    same_increment_tolerance_m=1e-9,source_sample=sample,report=completion['report'])
dest=root/'ChatGPT/world_model/evidence/LP_R04_20261025/bed_completion_qualification_20261029_q5.json'
with dest.open('x',encoding='utf-8') as f:
    json.dump(result,f,indent=2);f.flush();os.fsync(f.fileno())
