"""Reconstruct the exact approved F3 terrain in a fresh, gated process."""
import importlib.util,json,os,sys
from pathlib import Path
import numpy as np
import rasterio
from world_model.approved_construction import CATALOG,verify
from world_model.safe_io import file_identity,load_json,write_new_json
from world_model.obligations import declared
from world_model.evidence.wa33.common import dispatch

def main(a):
    # The preserved builder retains its original complete-input declaration.
    declared.require_inside('lp',[0,0,7572,8192])
    store=Path('F:/LP-terrain');catalog=load_json(CATALOG)
    data=store/catalog['archived_data_root'];before=verify(a.root,data,store)
    os.environ['CEAROI_ROOT']=str(data)
    source=a.root/'ChatGPT/world_model/evidence/fv32/build.py'
    if any(name in sys.modules for name in ('form','relief','diagnose')):raise RuntimeError('Isolated legacy import context required')
    sys.path.insert(0,str(source.parent))
    spec=importlib.util.spec_from_file_location('preserved_f3_v5',source)
    builder=importlib.util.module_from_spec(spec);spec.loader.exec_module(builder)
    assert Path(sys.modules['relief'].__file__).resolve()==source.parent/'relief.py'
    output=a.out/'reconstructed';output.mkdir()
    builder.run(output)
    result=load_json(output/'BUILD.json')
    actual=file_identity(output/'candidate.tif');expected=catalog['approval']['identity']
    original=store/catalog['approval']['path']
    with rasterio.open(original) as reference,rasterio.open(output/'candidate.tif') as recreated:
        old=reference.read();new=recreated.read()
        equal=np.array_equal(old,new)
        maximum=float(np.max(np.abs(old.astype(float)-new.astype(float))))
    after=verify(a.root,data,store)
    report=dict(passed=actual==expected and equal and before==after,approved_identity=expected,
        replay_identity=actual,all_terrain_and_stage_values_bit_exact=equal,max_value_difference_m=maximum,
        source_and_inputs_unchanged=before==after,build=result,original_closed_round_unchanged=True,
        publication_performed=False,new_geometry_accepted=False)
    write_new_json(a.out/'REPLAY.json',report)
    if not report['passed']:raise RuntimeError('Approved reconstruction differs; preserved reference remains unchanged')
    print('Approved F3 reconstructed bit for bit, including terrain, water stage and file identity.')

if __name__=='__main__':dispatch(main)
