"""Construct the selected whole basin, then run the same verified operation on its peers."""
import argparse,io,json,os,traceback,hashlib
from pathlib import Path
import numpy as np
from world_model.lp_plain_catchment import PlainCatchments,CENSUS,REG_SHA,MODEL
from world_model.safe_io import file_identity,load_json
from world_model.checkpoint import CheckpointStore
from world_model.completion import canonical_bytes

HERE=Path(__file__).resolve().parent
def run(out):
    model=PlainCatchments(Path(os.environ['CEAROI_ROOT']))
    first=next(iter(model.rows))
    mode=os.environ.get('LP_CATCHMENT_MODE','first')
    keys=[first] if mode=='first' else list(model.rows)[1:]
    if mode!='first':
        assert load_json(HERE/os.environ['LP_CATCHMENT_FIRST']/'out/BUILD.json')['rows'][0]['accepted']
    if mode=='repair':
        prior=load_json(HERE/os.environ['LP_CATCHMENT_PRIOR']/'out/BUILD.json')['rows']
        keys=[tuple(row['outlet_yx']) for row in prior if not row['accepted']]
    adjoining=[]
    if mode=='seams':
        prior=load_json(HERE/os.environ['LP_SHARED_CATCHMENTS']/'out/READY.json')
        keys=[tuple(key) for key in prior['excluded_for_pairwise_seam']]
        adjoining=prior['accepted']
    if mode=='junction':
        prior=load_json(HERE/'check_r5/out/READY.json')
        keys=[(2357,7179),(2358,7180)]
        assert prior['excluded_for_pairwise_seam']==[[2358,7180]]
        adjoining=[r for r in prior['accepted'] if tuple(r['outlet_yx']) not in keys]
    saved=[]
    for key in keys:
        result,row=model.make(key,6,adjoining=adjoining)
        if result is not None:
            primary_share=row['selected']['texture_share']
            replay,larger=model.make(key,10,texture_shares=(primary_share,),adjoining=adjoining)
            if replay is None:
                for share in (.85,.7,.55,.4):
                    if share>=primary_share:continue
                    small,small_row=model.make(key,6,texture_shares=(share,),adjoining=adjoining)
                    if small is None:continue
                    replay,larger=model.make(key,10,texture_shares=(share,),adjoining=adjoining)
                    if replay is not None:
                        result,row=small,small_row
                        break
            row['larger_comparison']=larger.get('attempted',[])
            row['two_sizes_match']=replay is not None
            if replay is not None:
                for name in ('land_height_m','water_surface_m','divide_collar_m','native_y','native_x'):
                    if not np.allclose(result[name],replay[name][4:-4,4:-4],rtol=0,atol=1.e-6,equal_nan=True):
                        row['two_sizes_match']=False
                        row.setdefault('different_fields',[]).append(name)
            if not row['two_sizes_match']:row['accepted']=False
        if row['accepted']:
            code=file_identity(MODEL/'lp_plain_catchment.py')['sha256']
            ident=f'b24_74_{key[0]}_{key[1]}'
            sig=hashlib.sha256(canonical_bytes(dict(native=model.rows[key]['identity'],regional=REG_SHA,code=code,seed=row['seed']))).hexdigest()
            folder=out/ident
            journal=folder/'journal'
            journal.mkdir(parents=True,exist_ok=True)
            store=CheckpointStore(journal,sig,max_blob_bytes=6500000,max_entries=1)
            with io.BytesIO() as f:
                np.savez_compressed(f,**result)
                state=dict(schema='lp-whole-plain-catchment-v1',regional_sha256=REG_SHA,native=model.rows[key]['identity'],
                    module_sha256=code,datum='Cearoi planet mean sea level',**row)
                rec=store.commit(f.getvalue(),state)
            assert store.recover()[0]==rec
            row.update(id=ident,journal=str(journal.relative_to(HERE.parents[3]).as_posix()),commit=file_identity(journal/'commit-000001.json'),blob=rec['blob'])
            if mode=='junction':
                adjoining.append(dict(row,global_origin=row['global_fine_origin']))
        saved.append(row)
        (out/'BUILD.json').write_text(json.dumps(dict(rows=saved),indent=2,allow_nan=False)+'\n',encoding='utf-8')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
    args=p.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    try:run(args.out)
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
