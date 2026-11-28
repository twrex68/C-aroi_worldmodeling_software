"""Build and retain the local shelf and dying scour beyond the northern opening."""
import numpy as np
from world_model.lp_production_store import publish
from world_model.safe_io import file_identity,load_json
from world_model.obligations import declared
from common import HERE,POLICY,cli,save,inputs
from form import calculate

def run(work,out):
    data,store,tf,meta,source,combined,options,flanks=inputs()
    with np.load(HERE/'census_r1/out/COAST.npz') as f,np.load(HERE/'guards_r1/out/GUARD.npz') as g:
        np.testing.assert_array_equal(f['along'],g['along'])
        np.testing.assert_array_equal(f['across'],g['across'])
        args=[f[k] for k in ('along','across','wet')]+[g['free']]+[f[k] for k in ('shore_m','legacy_bed','guide')]
        full=calculate(*args)
        # Compare against a crop that still includes the complete face and all of the fade.
        smaller=calculate(args[0],args[1][2:-2],*[v[2:-2] for v in args[2:6]],args[-1])
        for k in ('bed_m','scour_m','new','stage_m'):
            np.testing.assert_array_equal(full[k][2:-2],smaller[k])
        assert not np.any(full['new'] & ~(f['wet'] & g['free']))
    bed,scour,new=full['bed_m'],full['scour_m'],full['new']
    terminal=new & (full['station_m']>=33000)
    assert terminal.any() and np.all(scour[terminal]==0.) and new.any()
    assert np.all(bed[new]<0.) and np.all(full['stage_m'][new]==0.)
    name='terrain/fjords/r13-1/northern-shelf-blend-250m.npz'
    index='restart/fjords/r13-1/northern-shelf-blend.json'
    np.savez_compressed(work/'shelf.npz',**full)
    summary=dict(terrain=name,index=index,registry_sha256=declared.record()['registry_sha256'],
                 previous_georegistration=meta['products']['restart'],sample_pitch_m=250,
                 instructions='Sample-centre native row/column = [along_m, across_m] @ inverse(matrix) + face. Bed and stage in metres.',
                 native_to_along_across_m=meta['native_to_along_across_m'],face_native_yx=meta['face_native_yx'],
                 external_control='D-123',new_250m_samples=int(new.sum()),terminal_zero_scour_samples=int(terminal.sum()),
                 face_beyond_sill_km=22.5,fade_start_route_km_from_face=11,fade_end_route_km_from_face=33,
                 measured_axis_end_km_from_face=float(full['station_m'][new].max()/1000),sill_m=-170.,stage_m=0.)
    save(work/'index.json',summary)
    files={name:work/'shelf.npz',index:work/'index.json'}
    receipt=publish(store,'r13-northern-shelf-blend-v1',{k:(p,file_identity(p)) for k,p in files.items()},summary,load_json(POLICY),work)
    save(out/'BUILD.json',dict(status='PASS',release=receipt,**summary))

if __name__=='__main__':cli(run)
