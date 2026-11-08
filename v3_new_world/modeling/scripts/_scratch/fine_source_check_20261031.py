"""REUSE CHECK: source-support v17 extends v16; geometry v3 supplies all maps.
This bounded readback follows tributary-source qualification, reusing its saved
complete footprint and provenance. It does not implement a second rasterizer,
carver, router or bank gate. Analytic and real checks exercise the same helper.
"""
import argparse,ast,contextlib,hashlib,json,os,sys
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import cearoi_s12_sheet_geom_v3 as G
import l3_source_support_v17 as N

ap=argparse.ArgumentParser()
for k in ('tributary','slug','work','out'):ap.add_argument('--'+k,required=True)
ap.add_argument('--step-km',required=True,type=float)
ap.add_argument('--max-cells',required=True,type=int)
a=ap.parse_args();work=Path(a.work);out=Path(a.out);work.mkdir();out.mkdir()
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
with (work/'launch.log').open('x',encoding='utf-8') as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
    try:
        checks=[];scripts=Path(N.__file__).parent
        funcs=lambda p:{n.name:ast.dump(n) for n in ast.parse(p.read_text(encoding='utf-8')).body if isinstance(n,ast.FunctionDef)}
        old=funcs(scripts/'l3_source_support_v16.py');new=funcs(Path(N.__file__))
        assert all(new[k]==v for k,v in old.items());checks.append('all_parent_functions_AST_identical')
        testframe=dict(H=8,W=8,lat_n=40.,lon_w=80.,dlat_deg=.01,dlon_deg=.01)
        g=G.sheet_geom(a.slug,frame=testframe);yy,xx=np.mgrid[:8,:8]
        native=dict(height=(300+yy*2+xx*3).astype(np.float32),basin=(yy>=2)&(yy<=5)&(xx>=2)&(xx<=5),
                    held=(yy==3)&(xx==3),water=(yy==4)&(xx==4),source_cls=np.full((8,8),12,np.uint8),
                    district=np.full((8,8),6,np.uint8),minimum=np.zeros((8,8),np.float32),origin_yx=np.array([0,0]))
        frame=N.plan_fine_frame(g,[0,8,0,8],a.step_km,a.max_cells)
        sample,report=N.prepare_fine_support(native,g,frame,12,6)
        assert not np.any(sample['editable']&(sample['source_protected']|sample['water']))
        assert report['represented_native_basin_cells']==16
        fg=G.sheet_geom(a.slug,frame=frame);lat,lon=fg.latlon(np.arange(frame['H'])[:,None],np.arange(frame['W'])[None,:])
        y,x=g.inverse(lat,lon);valid=sample['valid']
        assert np.max(abs(sample['baseline_m'][valid]-(300+2*y+3*x)[valid]))<5e-5
        assert np.isnan(sample['baseline_m'][~valid]).all()
        checks.extend(['analytic_plane_registration','single_native_cell_protection_and_water_survive','unknown_exterior_not_extrapolated'])
        try:N.plan_fine_frame(g,[0,8,0,8],a.step_km,1)
        except ValueError:checks.append('overbudget_complete_frame_refused')
        else:raise AssertionError('missing cell gate')
        root=Path(a.tributary);record=json.loads((root/'TRIBUTARY.json').read_text(encoding='utf-8'))
        payload=root/'native_support.npz';assert sha(payload)==record['payload_sha256']
        with np.load(payload,allow_pickle=False) as z:native={k:z[k] for k in z.files}
        assert int(native['basin'].sum())==record['native_basin_cells']==1978
        assert np.all(native['source_cls'][native['basin']]==12) and np.all(native['district'][native['basin']]==6)
        g=G.sheet_geom(a.slug);assert sha(g.source)==record['source_hashes'][str(Path(g.source))]
        frame=N.plan_fine_frame(g,record['native_support_bbox'],a.step_km,a.max_cells)
        arrays,report=N.prepare_fine_support(native,g,frame,12,6)
        checks.extend(['complete_actual_basin_occupancy','actual_maximum_physical_spacing','actual_inverse_forward_registration'])
        target=out/'fine_source_support.npz'
        with target.open('xb') as stream:np.savez_compressed(stream,**arrays);stream.flush();os.fsync(stream.fileno())
        with np.load(target,allow_pickle=False) as saved:
            assert set(saved.files)==set(arrays)
            for k,v in arrays.items():assert np.array_equal(saved[k],v,equal_nan=True)
        checks.append('saved_all_array_independent_readback')
        report.update(checks=checks,payload_sha256=sha(target),source_payload_sha256=sha(payload),
                      source_record_sha256=sha(root/'TRIBUTARY.json'),script_sha256=sha(__file__),
                      adapter_sha256=sha(N.__file__),geometry_sha256=sha(g.source),
                      source_path=str(payload),source_record_path=str(root/'TRIBUTARY.json'),
                      receiving_path_status='native descending path preserved in source record; fine interface unproven')
        with (out/'QUALIFICATION.json').open('x',encoding='utf-8') as stream:json.dump(report,stream,indent=2);stream.flush();os.fsync(stream.fileno())
        print(json.dumps(report,indent=2))
    except BaseException:
        import traceback
        traceback.print_exc();raise
