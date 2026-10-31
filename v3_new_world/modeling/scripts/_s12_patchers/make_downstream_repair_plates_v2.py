"""Extend the existing review compositor for three approved repair plates.
REUSE CHECK: bed_full_review_plates_20261030 already owns physical aspect,
locator, scale, common ETOPO sampling, coverage and manifests. Keep that line.
"""
import ast,hashlib,os
from pathlib import Path
def main():
 here=Path(__file__).resolve().parents[1];p=here/'_scratch/bed_full_review_plates_20261030.py'
 assert hashlib.sha256(p.read_bytes()).hexdigest()=='c9771ae92123510504c03c96bcb2ea2bb5adbed901fb1ec9acbf452d001912aa'
 body=p.read_text(encoding='utf8')
 def change(old,new):
  nonlocal body
  assert body.count(old)==1,old;body=body.replace(old,new,1)
 change("downstream='--downstream-final-review' in sys.argv", "downstream='--downstream-final-review' in sys.argv\nrepair=False;repair_phase='';repair_labels=[]")
 change('    args=ap.parse_args()', '''    ap.add_argument('--repair-evidence')
    args=ap.parse_args();repair=bool(args.repair_evidence)
    if repair:
        repair_proof=read(Path(args.repair_evidence));assert repair_proof['passed']
        old_routes=read(ev/'downstream_saved_route_trace_20261030/DIAGNOSIS.json')''')
 change('out.mkdir()', '''if repair:
    paths[1]=rf/'downstream_review_20261030_carved_interiors_lp/drainage_integrity_20261030_native_continuation_lp/lp_elev_integrity.npy'
    paths[2]=rf/'drainage_integrity_20261030_lone225_local_v7_lp/lp_elev_integrity.npy'
out.mkdir()''')
 old="        if downstream:labels=['Completed downstream land','Accepted carving + outlet repair','F80 — older complete-chain reference']"
 change(old,old+"\n        if repair:labels=list(repair_labels)")
 old="                if downstream:labels=['Completed downstream land','Accepted input — before',f'ETOPO 2022: {ref}']"
 change(old,old+"\n                if repair:labels=[repair_labels[0],repair_labels[1],f'ETOPO 2022: {ref}']")
 anchor="            if ident==-16:"
 overlay='''            if repair and repair_phase=='seam':
                for sy,sx,col in [(3734,3768,'#F05228'),(3754,3724,'#00DFFF')]:
                    if y0<=sy<y1 and x0<=sx<x1:
                        xp,yp=ox+(sx-x0)*dx*k,oy+(sy-y0)*dy*k
                        d.ellipse((xp-6,yp-6,xp+6,yp+6),outline=col,width=3)
            if repair and repair_phase=='routes':
                trace_sets=[repair_proof['repair_traces']['final'],old_routes['stages'][-1]['traces'],old_routes['stages'][0]['traces']]
                selected=[r for r in trace_sets[j] if y0<=r['source_yx'][0]<y1 and x0<=r['source_yx'][1]<x1]
                for tr in selected:
                    pts=np.asarray(tr['path']);assert ((pts[:,0]>=y0)&(pts[:,0]<y1)&(pts[:,1]>=x0)&(pts[:,1]<x1)).all()
                    xy=list(zip(ox+(pts[:,1]-x0)*dx*k,oy+(pts[:,0]-y0)*dy*k))
                    d.line(xy,fill='#FFDA00',width=3);xp,yp=xy[-1]
                    d.ellipse((xp-4,yp-4,xp+4,yp+4),fill='#00DFFF' if tr['terminal_water'] else '#F05228')
                text(d,(xx+210,top+rh-55),f'{len(selected)} approaches; '+str(sum(r['terminal_water'] for r in selected))+' reach water',small)
'''
 change(anchor,overlay+anchor)
 anchor="if downstream:\n    r=next(r for r in audit['rows'] if r['lone']==225);"
 block='''if repair:
    repair_phase='seam';repair_labels=['Repaired downstream','Earlier blocked downstream','Accepted carving + outlet']
    spill=repair_proof['spill_screens'][0]
    plate('05_seam_spill','05  Seam repair — original basin depth and accepted outlet',[
        ('Complete lone 225 and surrounding drainage',(3698,3671,3802,3805),225,None),
        ('Basin and outlet detail',(3710,3705,3775,3795),None,None)],
        'Does the restored basin exit blend naturally while retaining the accepted carving?',
        f"Orange: existing basin {spill['incoming_closure_m']:.1f} m original / {spill['final_closure_m']:.1f} m now (earlier 839.7 m). Cyan: accepted outlet, zero closure. No new erosion.")
    repair_phase='routes'
    plate('06_prescribed_routes','06  Prescribed approaches — raw downhill paths restored',[
        ('First receiving system: both flagged approaches',(2175,2745,2210,2790),None,None),
        ('Second receiving system: all eight flagged approaches',(2188,2645,2235,2700),None,None)],
        'Do these restored approaches fit the surrounding prescribed water geography?',
        'Yellow: complete raw downhill paths; cyan endpoint: source water; orange endpoint: blocked. All ten flagged approaches shown; water levels unchanged.')
    records[-1]['flagged_sources_shown']=10
    repair_phase='detail';repair_labels=['Repaired downstream','Earlier downstream baseline','F80 — older complete chain']
    paths[2]=rf/'drainage_integrity_20261001_c2_lp/lp_elev_integrity.npy';surfaces[2]=np.load(paths[2],mmap_mode='r')
    plate('07_downstream_detail_etopo','07  Downstream detail — original, repaired and ETOPO',[
        ('Inland sample: full changed / held context',(3300,5300,3440,5440),None,None),
        ('Same inset: Allegheny Plateau comparison',(3310,5310,3430,5430),None,'allegheny_plateau'),
        ('Same inset: Appalachian Valley and Ridge',(3310,5310,3430,5430),None,'appalachian_vr')],
        'Is the eligible plains carving sufficiently varied and naturally organized?',
        'Matched physical extents and 2 km sampling, no height scaling. Protected Riftlands and accepted mountain carving retained. Earth relief is a comparator, not a target.')
    assert len(records)==3
    manifest=dict(status='REPAIR_REVIEW_PENDING',terrain_accepted=False,plates=records,hydrology_readback_sha256=hashlib.sha256(Path(args.repair_evidence).read_bytes()).hexdigest(),
        renderer_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),contract_sha256=hashlib.sha256(Path(args.contract).read_bytes()).hexdigest(),seconds=time.perf_counter()-t,
        reference_sha256={n:hashlib.sha256((rf/'etopo2022_windows_20260924_v1'/f'{n}.npz').read_bytes()).hexdigest() for n in ('allegheny_plateau','appalachian_vr')})
    with (out/'MANIFEST.json').open('x',encoding='utf8') as f:json.dump(manifest,f,indent=2);f.flush();os.fsync(f.fileno())
    raise SystemExit(0)
'''
 change(anchor,block+anchor)
 ast.parse(body);out=here/'_scratch/bed_full_review_plates_20261031_v2.py';assert not out.exists()
 with out.open('x',encoding='utf8',newline='\n') as f:f.write(body);f.flush();os.fsync(f.fileno())
if __name__=='__main__':main()
