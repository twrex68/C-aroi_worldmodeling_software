"""Verify audit arithmetic/provenance and stream reduction against brute force."""
from pathlib import Path
import argparse
import json
from types import SimpleNamespace
import zipfile
import numpy as np
from PIL import Image
from audit_district_transitions_20260920_v1 import (
    ROOT,RF,SCRIPTS,BLOCK,CODES,sha,stream_counts,components,source_definitions,dump)


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--audit',required=True);a=ap.parse_args()
    audit=Path(a.audit);out=audit/'verification_v1';out.mkdir(exist_ok=False)
    checks=[]
    def check(name,ok,detail=None):
        checks.append(dict(name=name,passed=bool(ok),detail=detail))
        if not ok:raise AssertionError(name)
    # Irregular dimensions test both cropped strips and final short row block.
    arr=(np.arange(197*203).reshape(197,203)%11).astype(np.int16)
    np.savez_compressed(out/'stream_fixture.npz',field=arr,_meta=np.array('Synthetic audit reduction fixture; no terrain'))
    c,tail,shape=stream_counts(out/'stream_fixture.npz','field',{'target':lambda q:q>5})
    brute=np.array([[(arr[y:y+96,x:x+96]>5).sum() for x in (0,96)] for y in (0,96)])
    check('stream_matches_brute_force_including_partial_edges',
          np.array_equal(c['target'],brute) and int(brute.sum())+tail['target']==int((arr>5).sum()))
    # Distinguish cardinal disconnection from legitimate diagonal continuity.
    diag=np.eye(3,dtype=bool)
    check('connectedness_conventions',len(components(diag))==1 and len(components(diag,False))==3)
    report=json.loads((audit/'audit_results.json').read_text())
    for row in report['sheets']:
        slug=row['sheet']
        with np.load(audit/f'{slug}_audit_fields.npz') as f:
            d=f['district'];ii=f['instance'];land=f['land_pixels']
        rep=json.loads((RF/f'districts_20260920_v6/{slug}_districts.json').read_text())
        counts=sum(rec['geometry']['n_blocks'] for rec in rep['instances'])
        check(slug+'_instance_coverage_reconciles',counts+row['missing_instance_blocks']==int((d>0).sum()))
        check(slug+'_class_counts_reconcile',all(int((d==c).sum())==rep['class_counts'].get(code,0) for c,code in CODES.items()))
        check(slug+'_land_count_reconciles',int(land.sum())+row['cropped_land_pixels']==row['total_land_pixels'])
        p=RF/f'partition_20260920_v3/{slug}_partition.json'
        pr=json.loads(p.read_text())
        expected=sum(v for k,v in pr['class_px'].items() if k not in ('ocean','fjord'))
        check(slug+'_land_matches_independent_partition_report',expected==row['total_land_pixels'],dict(actual=row['total_land_pixels'],expected=expected))
    sources=json.loads((audit/'input_provenance.json').read_text())
    for source in sources:
        p=ROOT/source['path']
        if 'sha256' in source:
            check('unchanged:'+source['path'],sha(p)==source['sha256'])
        else:
            with zipfile.ZipFile(p) as zz:
                ok=p.stat().st_size==source['bytes'] and all(zz.getinfo(m['name']).CRC==m['crc32'] and zz.getinfo(m['name']).file_size==m['bytes'] for m in source['members'])
            check('unchanged_archive_members:'+source['path'],ok)
    # Independent spherical distance validates the local-metric probe.
    probe=json.loads((audit/'execution_probes_v1/probe_results.json').read_text())['diagonal']
    env=dict(np=np,json=json,Path=Path,M=SimpleNamespace(WORLD_LAT_MAX=84.375,KM_PER_DEG=2*np.pi*10509/360))
    source_definitions(SCRIPTS/'cearoi_native_geom_v1.py',['NativeTransform'],env)
    nt=env['NativeTransform'].from_json(RF/'c1/refit_drymatched_20260918/sironia/candidate_transform.json')
    by,bx=probe['block_rc'];y=(by+.5)*BLOCK-.5;x=(bx+.5)*BLOCK-.5
    la,lo=nt.latlon(y,x);lb,lob=nt.latlon(y-1,x-1)
    la,lo,lb,lob=np.radians([la,lo,lb,lob])
    hav=np.sin((lb-la)/2)**2+np.cos(la)*np.cos(lb)*np.sin((lob-lo)/2)**2
    distance=float(2*10509*np.arcsin(np.sqrt(hav)))
    relative=abs(distance/probe['exact_diagonal_km']-1)
    check('diagonal_probe_agrees_with_great_circle',relative<.001,
          dict(great_circle_km=distance,local_metric_km=probe['exact_diagonal_km'],relative_difference=relative,
               tolerance_note='0.1% numerical consistency check, not a terrain acceptance limit'))
    paths=list((audit/'review_maps_v2').glob('*_review.png'))
    check('eleven_readable_review_images',len(paths)==11)
    for p in paths:
        with Image.open(p) as im:check('image_dimensions:'+p.name,im.width>700 and im.height>=740)
    doc=ROOT/'ChatGPT/CEAROI_DISTRICT_TRANSITION_READINESS_AUDIT_2026-09-20.md'
    # Link existence for local Markdown links only.
    import re
    targets=re.findall(r'\]\(<([^>]+)>\)',doc.read_text(encoding='utf-8'))
    check('report_local_links_exist',all(Path(p).exists() for p in targets),len(targets))
    dump(out/'verification.json',dict(status='passed',checks=checks,count=len(checks),
        _meta='Audit evidence verification only; production readiness remains blocked by findings in the report.'))
    (out/Path(__file__).name).write_bytes(Path(__file__).read_bytes())
    print(len(checks),'verification checks passed')


if __name__=='__main__':main()
