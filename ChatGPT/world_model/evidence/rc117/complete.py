"""Finish the native-geometry and review-source preservation closure."""
import hashlib,json,shutil,subprocess
from pathlib import Path
from world_model.safe_io import file_identity,load_json,write_new_json
from world_model.obligations import declared
from world_model.evidence.wa33.common import dispatch

def main(a):
    assert declared.record()['declaration']['no_world_region']
    path=a.root/'ChatGPT/world_model/approved_constructions/lp_f3_v5.json';catalog=load_json(path)
    (a.out/'CATALOG-BEFORE.json').write_bytes(path.read_bytes())
    for relative,commit in [
        ('v3_new_world/modeling/scripts/cearoi_native_geom_v1.py','ec5fff7b6'),
        ('v3_new_world/modeling/scripts/cearoi_metric_v1.py','ec5fff7b6'),
        ('ChatGPT/world_model/evidence/fv31/map.py','56e90e056'),
        ('ChatGPT/world_model/evidence/fv30/map.py','f551bfa31'),
        ('ChatGPT/world_model/evidence/fv30/scout.py','f5c7e0c0c')]:
        raw=subprocess.check_output(['git','show',commit+':'+relative],cwd=a.root)
        identity=file_identity(a.root/relative)
        assert hashlib.sha256(raw).hexdigest()==identity['sha256'],relative
        catalog['sources'][relative]=dict(identity=identity,preserved_commit=commit)
    catalog['safety_harness']={p:file_identity(a.root/p) for p in [
        'ChatGPT/world_model/safe_io.py','ChatGPT/world_model/contracts.py',
        'ChatGPT/world_model/obligations/declared.py','ChatGPT/world_model/obligations/obligations_gate.py',
        'ChatGPT/world_model/obligations/registry_lib.py']}
    catalog['safety_harness_policy']='Replay uses the current gate and current rulings; these support versions are recorded separately from the immutable construction.'
    source=a.root/'ChatGPT/world_model/evidence/fv32/map_r3/out/F3-fork-v5-shaded-relief.png'
    identity=file_identity(source)
    assert identity['sha256']=='73dde0305fce0c8016c17beddd82d4ea538006ac9941902d7652aecea5fd2c28'
    store=Path('F:/LP-terrain');relative='restart/approved-construction/LP-F3-v5/reference/F3-fork-v5-shaded-relief.png'
    target=store/relative
    if not target.exists():target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(source,target)
    assert file_identity(target)==identity
    catalog['reference_view']=dict(root='store',path=relative,identity=identity,native_pixels=[520,440],pitch_m=50.)
    catalog['inputs'].append(dict(root='store',path=relative,identity=identity,role='unchanged approved physical-light reference view'))
    temporary=path.with_name(path.name+'.tmp');temporary.write_text(json.dumps(catalog,indent=2)+'\n');temporary.replace(path)
    from world_model.approved_construction import verify
    result=verify(a.root,store/catalog['archived_data_root'],store,path)
    write_new_json(a.out/'COMPLETE.json',dict(catalog=file_identity(path),verification=result))
    print('F3 full numerical and reference-view source closure preserved; original data mirror verified.')

if __name__=='__main__':dispatch(main)
