"""Build the next ranked deferred coast on paired 32 and 40 km contexts."""
import os
from pathlib import Path
import sys
import tempfile

import numpy as np
import rasterio

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'fd40'))
from build_face_v3 import (APPROVED, FRAME, MASTER, NO, OUTPUT, POLICY, STORE, FineGeography,
    NativeTransform, check_fit, declared, dispatch, file_identity, load_json, native_extent,
    publish, save, signed_profiles, verify_production_inputs, write)
from survey import screen

WIDTHS = (640,800)
CANDIDATES = (
    ('LP_branch_o25',[533,1372,593,1527]),
    ('LP_branch_o556',[303,2099,361,2274]),
    ('LP_branch_o3177',[1124,5558,1181,5665]),
    ('LP_branch_o3516',[97,6744,156,6965]),
    ('LP_branch_o716',[563,3349,617,3479]),
    ('LP_branch_o2469',[313,5523,370,5690]),
)
QUEUE='restart/fjords/v5/northern-facb87e2841a/fork-queue.json'
RELEASE='releases/northern-fjords-v5-facb87e2841a.json'


def retain(args, candidate, coords, tests, outputs, crs, registry, survey):
    a,b = outputs
    known_a,known_b = a[0][0]!=NO,b[0][0]!=NO
    common = known_a & known_b
    support = known_a ^ known_b
    stage = common & (a[0][1] != b[0][1])
    detailed = a[2]['registered_detailed_land']
    np.testing.assert_array_equal(detailed,b[2]['registered_detailed_land'])
    controls = a[2]['fixed'] | b[2]['fixed'] | a[2]['shelf'] | b[2]['shelf'] | a[2]['approved_F3'] | b[2]['approved_F3']
    differing = support | stage
    assert not np.any(support & detailed) and not np.any(differing & controls)
    delta = np.abs(a[0][0,common]-b[0][0,common])
    comparison = dict(common_numeric_cells=int(common.sum()), support_difference=int(support.sum()),
        common_stage_difference=int(stage.sum()), varying_stage_in_registered_detailed_land=int((stage&detailed).sum()),
        differences_on_fixed=0,differing_positions=np.argwhere(differing)[:64].tolist(),
        maximum_height_difference_m=float(delta.max()),RMSE_m=float(np.sqrt(np.mean(delta**2))))
    with tempfile.TemporaryDirectory(dir=args.work) as tmp:
        work=Path(tmp)
        pairs={}
        for width,(data,affine,masks) in zip(WIDTHS,outputs,strict=True):
            terrain=work/f'coast-{width}.tif'
            ownership=work/f'ownership-{width}.npz'
            write(terrain,data,crs,affine)
            np.savez_compressed(ownership,**masks)
            with rasterio.open(terrain) as dst:
                np.testing.assert_array_equal(dst.read(),data)
            pairs[width]=(terrain,ownership)
        branch=candidate['branch']
        tag='fd43-'+branch.split('_')[-1]+'-'+file_identity(pairs[WIDTHS[-1]][0])['sha256'][:14]
        paths,payload={},{}
        for width,(terrain,ownership) in pairs.items():
            tif=f'terrain/fjords/v6/{tag}/coast-{width}.tif'
            mask=f'restart/fjords/v6/{tag}/ownership-{width}.npz'
            paths[str(width)]=dict(terrain=tif,ownership=mask)
            payload[tif]=(terrain,file_identity(terrain))
            payload[mask]=(ownership,file_identity(ownership))
        receipt=f'restart/fjords/v6/{tag}/construction.json'
        record=dict(status='PASS', registry=registry, branch=branch, source_tile=candidate['tile'],
            native_bounds=tests[-1]['native_bounds'],output_shape=[OUTPUT,OUTPUT],
            cells_missing_in_expanded_predecessor=coords.tolist(),fits=tests,comparison=comparison,files=paths,
            receipt=receipt, survey_identity=file_identity(survey), workers={
                p.name:file_identity(p) for p in (Path(__file__),HERE.parent/'fd40/build_face_v3.py',
                HERE.parent/'fd40/survey.py',HERE.parent/'fo38/coast_form.py')})
        journal=work/'construction.json'
        save(journal,record)
        payload[receipt]=(journal,file_identity(journal))
        result=publish(STORE,tag,payload,dict(registry=registry,branch=branch,construction=receipt),load_json(POLICY),work)
        return dict(**record, release=result['manifest'])


def main(args):
    root=Path(os.environ['CEAROI_ROOT'])
    for _,bounds in CANDIDATES:
        declared.require_inside('lp',bounds,root=root)
    registry=declared.record()['registry_sha256']
    survey=HERE.parent/'fd40/survey_r1/out/SURVEY.json'
    candidates=load_json(survey)
    assert candidates['status']=='PASS' and candidates['registry']==registry
    checked=load_json(STORE/RELEASE)
    assert checked['summary']['registry']==registry and file_identity(STORE/QUEUE)==checked['files'][QUEUE]
    queue=load_json(STORE/QUEUE)
    rule={r['branch']:r for r in queue['deferred'] if 'unjoined water or missing ground' in r['reason']}
    known={tuple(item['tile']) for item in queue['completed']}
    source=load_json(HERE.parent/'fa33/sites_r2/out/SITES.json')
    verify_production_inputs(source)
    profiles=signed_profiles()
    geo=FineGeography(root,profiles)
    out=args.out/'BUILT.json'
    summary=dict(status='RUNNING',registry=registry,queue=QUEUE,results=[],holds=[])
    with rasterio.open(STORE/MASTER) as master, rasterio.open(load_json(APPROVED)['terrain']) as accepted:
        for name,bounds in CANDIDATES:
            site=next(x for x in source['queue'] if x['tile']==rule[name]['tile'])
            assert native_extent(tuple(site['tile']),max(WIDTHS),geo.tf,root)==bounds
            row=next((x for x in candidates['sites'] if x['branch']==name),None)
            source_record=survey
            if row is None:
                row=screen(rule[name],site,geo,master,accepted,root,known)
                source_record=args.out/('SCREEN-'+name.split('_')[-1]+'.json')
                save(source_record,row)
            coords=np.asarray(row.get('former_gap_cells',[]),dtype=int).reshape(-1,2)
            if not len(coords):
                summary['holds'].append(dict(branch=name,screen=row))
                save(out,summary)
                continue
            tests,outputs=[],[]
            try:
                for width in WIDTHS:
                    output,test=check_fit(width,site,geo,master,accepted,profiles,root,coords)
                    if (output is not None and test['physical_face']==0 and
                            test['missing_detail']==test['unsupported_wet']==0 and
                            test['former_gap_to_open_sea']==len(coords)):
                        test.update(status='PASS',coverage_origin='Full-width native coastline and marine support')
                    tests.append(test)
                    outputs.append(output)
                    if test['status']!='PASS':
                        break
                if len(tests)!=len(WIDTHS) or any(test['status']!='PASS' for test in tests):
                    summary['holds'].append(dict(branch=name,tests=tests))
                else:
                    result=retain(args,site,coords,tests,outputs,master.crs,registry,source_record)
                    summary['results'].append(dict(branch=name,release=result['release'],receipt=result['receipt'],
                        native_bounds=bounds,prior_neighbours=row.get('ordinary_neighbours',[]),
                        recovered_gaps=len(coords),comparison=result['comparison']))
            except (AssertionError,ValueError) as e:
                summary['holds'].append(dict(branch=name,exception=repr(e),tests=tests))
            save(out,summary)
    summary['status']='PASS' if summary['results'] else 'HOLD'
    save(out,summary)


if __name__=='__main__':
    dispatch(main)


