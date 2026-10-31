"""Use the one detail plate for pilot judgment, retaining two final repair plates.
REUSE CHECK: extends the preceding compositor; same geometry, imagery and metrics.
"""
import ast,hashlib,os
from pathlib import Path
def main():
 here=Path(__file__).resolve().parents[1];p=here/'_scratch/bed_full_review_plates_20261031_v2.py'
 assert hashlib.sha256(p.read_bytes()).hexdigest()=='a6fb5e777a4a52fb9d6a7824d02abd8e0d884a8561ac22e0e2cdb72bd525b2ef'
 parent=p.read_text(encoding='utf8');body=parent
 def change(old,new):
  nonlocal body
  assert body.count(old)==1,old;body=body.replace(old,new,1)
 change("downstream='--downstream-final-review' in sys.argv", "pilot='--detail-pilot' in sys.argv\ndownstream='--downstream-final-review' in sys.argv or pilot")
 change("    ap.add_argument('--repair-evidence')", "    ap.add_argument('--repair-evidence');ap.add_argument('--detail-pilot',action='store_true');ap.add_argument('--skip-detail',action='store_true');ap.add_argument('--baseline-contract')")
 change("if downstream:\n    cfg=read(Path(args.contract));bundle=Path(cfg['output_root'])", "if downstream and not pilot:\n    cfg=read(Path(args.contract));bundle=Path(cfg['output_root'])")
 change("if repair:\n    paths[1]=", """if pilot:
    cfg=read(Path(args.contract));baseline_cfg=read(Path(args.baseline_contract))
    paths[:2]=[Path(next(r for r in c['stages'] if r['stage']=='stageF')['height_output']) for c in (cfg,baseline_cfg)]
    for p in paths[:2]:assert read(p.parent/'READBACK.json')['passed']
if repair:
    paths[1]=""")
 change("        if repair:labels=list(repair_labels)", "        if repair:labels=list(repair_labels)\n        if pilot:labels=['Single detail pilot','Same-input baseline F','F80 — older complete chain']")
 change("                if repair:labels=[repair_labels[0],repair_labels[1],f'ETOPO 2022: {ref}']", "                if repair:labels=[repair_labels[0],repair_labels[1],f'ETOPO 2022: {ref}']\n                if pilot:labels=['Single detail pilot','Same-input baseline F',f'ETOPO 2022: {ref}']")
 anchor="if repair:\n    repair_phase='seam';"
 block='''if pilot:
    plate('07_downstream_detail_etopo','07  One detail pilot — unchanged total incision allocation',[
        ('Inland sample: changed plains and protected context',(3300,5300,3440,5440),None,None),
        ('Same inset: Allegheny Plateau comparison',(3310,5310,3430,5430),None,'allegheny_plateau'),
        ('Same inset: Appalachian Valley and Ridge',(3310,5310,3430,5430),None,'appalachian_vr')],
        'Is this plains carving sufficiently varied and naturally organized?',
        'Stage F pilot, not final terrain. Coarse/mid/fine shares 0.30/0.30/0.40; depth budget unchanged. Held geography retained; matched 2 km ETOPO, no height scaling.')
    manifest=dict(status='DETAIL_PILOT_REVIEW_PENDING',terrain_accepted=False,plates=records,source_sha256={str(p.relative_to(root)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths},
        renderer_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),contract_sha256=hashlib.sha256(Path(args.contract).read_bytes()).hexdigest(),seconds=time.perf_counter()-t)
    with (out/'MANIFEST.json').open('x',encoding='utf8') as f:json.dump(manifest,f,indent=2);f.flush();os.fsync(f.fileno())
    raise SystemExit(0)
'''
 change(anchor,block+anchor)
 start=body.index("    repair_phase='detail';");end=body.index("    assert len(records)==3",start)
 segment=body[start:end];body=body[:start]+"    if not args.skip_detail:\n"+''.join('    '+line if line.strip() else line for line in segment.splitlines(True))+body[end:]
 change("    assert len(records)==3", "    assert len(records)==(2 if args.skip_detail else 3)")
 change("manifest=dict(status='REPAIR_REVIEW_PENDING',terrain_accepted=False,plates=records,hydrology_readback_sha256=", "manifest=dict(source_sha256={str(p.relative_to(root)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths},status='REPAIR_REVIEW_PENDING',terrain_accepted=False,plates=records,hydrology_readback_sha256=")
 change("    for p in paths[:2]:assert read(p.parent/'READBACK.json')['passed']", "    for p in paths[:2]:assert read(p.parent/'READBACK.json')['passed']\n    pilot_samples=np.load(paths[0].parent/'detail_samples.npz');pilot_specs=read(paths[0].parent/'lp_heights_v17.json')['detail_samples']['spec']")
 change("            if repair and repair_phase=='seam':", """            if pilot and j<2:
                sample_name=next(r['name'] for r in pilot_specs if r['bbox']==list(box))
                eligible=pilot_samples[sample_name+'__detail_eligible'];boundary=eligible&~nd.binary_erosion(eligible)
                by,bx=np.where(boundary);d.point(list(zip(ox+bx*dx*k,oy+by*dy*k)),fill='#D858B4')
            if repair and repair_phase=='seam':""")
 change("    yy=125+rh*len(specs);", """        if pilot:
            sample_name=next(r['name'] for r in pilot_specs if r['bbox']==list(box));eligible=pilot_samples[sample_name+'__detail_eligible'];delta=surfaces[0][ss]!=surfaces[1][ss]
            coverage[-1].update(eligible_cells=int(eligible.sum()),held_cells=int(pilot_samples[sample_name+'__held'].sum()),changed_eligible=int((delta&eligible).sum()),changed_outside_eligible=int((delta&~eligible).sum()))
    yy=125+rh*len(specs);""")
 body=body.replace('Held geography retained; matched 2 km ETOPO, no height scaling.','Magenta: eligibility edge; matched 2 km ETOPO, no height scaling.')
 change("'Legend: blue = source water; green/brown/white = elevation; pink = lone footprint; green dot = original core; yellow = top or route.'", "'Legend: blue = source water; green/brown/white = elevation; magenta = eligible plains boundary. Protected terrain remains outside that boundary.' if pilot else 'Legend: blue = source water; green/brown/white = elevation; pink = lone footprint; green dot = original core; yellow = top or route.'")
 ast.parse(body);out=here/'_scratch/bed_full_review_plates_20261031_v3.py';assert not out.exists()
 with out.open('x',encoding='utf8',newline='\n') as f:f.write(body);f.flush();os.fsync(f.fileno())
 print('Parent renderer SHA',hashlib.sha256(p.read_bytes()).hexdigest())
if __name__=='__main__':main()
