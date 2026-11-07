"""Review the saved join in the existing source-inspection line.
REUSE CHECK: inspector v8 already supplies matched source plates; renderer v2
owns physical illumination; v24 retained data owns the tested fit. Add only
readback/rendering, no shaping, source assignment or new comparison framework.
"""
from pathlib import Path
import ast,hashlib
here=Path(__file__).resolve().parents[1];raw=(here/'_scratch/earth_source_inspection_20261031_v8.py').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='27d9812d49f3e1b4e0cf109131e1f44e9b6dd9f71794262cd95fc056ca1c48a1'
addition=r'''


def inspect_join_review():
    """Read exact saved source-only join; no terrain acceptance is inferred."""
    import os
    from numba import njit
    import cearoi_erosion_v4 as E
    ap=argparse.ArgumentParser()
    for key in ('join-review','source-atlas','out'):ap.add_argument('--'+key,required=True)
    a=ap.parse_args();src=Path(a.join_review);atlas=Path(a.source_atlas);out=Path(a.out);out.mkdir()
    sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    r=json.loads((src/'READBACK.json').read_text());before=json.loads((atlas/'READBACK.json').read_text())
    assert sha(src/'downhill_join.npz')==r['payload_sha256'] and sha(atlas/'joined_sources.npz')==before['payload_sha256']
    with np.load(src/'downhill_join.npz') as d:
        unconstrained=d['unconstrained'];constrained=d['constrained'];edges=d['edges'];drops=d['minimum_drops'];held=d['held'];witness=d['witness']
    with np.load(atlas/'joined_sources.npz') as d:original=d['source_atlas']
    actual=constrained.ravel()[edges[:,0]]-constrained.ravel()[edges[:,1]]
    assert np.all(actual>0) and np.all(actual>=drops-1e-7) and np.array_equal(constrained[held],original[held])
    # Independent local downhill-existence test: no production routing import.
    interior=constrained[1:-1,1:-1];lower=np.zeros(interior.shape,bool)
    for dy in (-1,0,1):
        for dx in (-1,0,1):
            if dy or dx:lower|=constrained[1+dy:constrained.shape[0]-1+dy,1+dx:constrained.shape[1]-1+dx]<interior
    assert lower.all()
    # A raw local terminal may be a flat rather than a physical depression.
    # Quantify zero-epsilon fill depths; do not call every flat a new basin.
    fill=njit(cache=False)(E.fill_epsilon.py_func);seeds=np.zeros(original.shape,bool);seeds[[0,-1]]=True;seeds[:,[0,-1]]=True
    depths={}
    for label,z in (('source_atlas',original),('unconstrained',unconstrained),('constrained',constrained)):
        depth=fill(z,seeds,0.,np.ones(8),False).reshape(z.shape)-z
        depths[label]=dict(max_fill_m=float(depth.max()),positive_fill_cells=int(np.sum(depth>1e-9)),fill_volume_m3=float(depth.sum()*75**2),scope='Censored artificial source-atlas frame; not surveyed basins.')
    page=Image.new('RGB',(1870,4710),'white');draw=ImageDraw.Draw(page)
    font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',22);small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',18)
    draw.text((20,12),'Source-join method review | six approved GIS adaptations | NOT a Cëaroi layout or candidate',font=font,fill='black')
    draw.text((20,45),'75 m samples; north up; light 315/45; vertical x2; common shade [0,1]; common +300 m display offset only',font=small,fill='black')
    titles=('Approved adapted inputs (deliberate seams)','Gradient join: drainage NOT protected','Join with explicit downhill constraints')
    fields=(original,unconstrained,constrained)
    for col,(label,z) in enumerate(zip(titles,fields)):
        left=20+620*col;draw.text((left,82),label,font=small,fill='black')
        rgb=RD.render(z+300.,.075,exag=2.,shade_transfer=(0.,1.));page.paste(Image.fromarray(rgb).resize((576,384),Image.Resampling.NEAREST),(left,112))
        draw.text((left,503),'Full engineering atlas: 16.2 x 10.8 km',font=small,fill='black')
    draw.text((20,539),'Right: zero interior raw terminals; every supplied path descends. This is not full hydrological/fidelity acceptance.',font=small,fill='black')
    draw.text((20,569),'Below: each panel is the same 5.4 x 5.4 km source footprint. Detail metrics are descriptive, not approval thresholds.',font=small,fill='black')
    for k,row in enumerate(r['references']):
        top=615+k*675;yy=(k//3)*72;xx=(k%3)*72
        draw.text((20,top),row['id'].replace('_',' '),font=font,fill='black')
        for col,z in enumerate(fields):
            left=20+620*col;rgb=RD.render(z+300.,.075,exag=2.,shade_transfer=(0.,1.))[yy:yy+72,xx:xx+72]
            page.paste(Image.fromarray(rgb).resize((576,576),Image.Resampling.NEAREST),(left,top+32))
            value=next(iter(row['source' if col==0 else 'joined'].values())) if col!=1 else next(iter(before['references'][k]['join_band_after'].values()))
            draw.text((left,top+615),f'0.3-1.2 km supported band RMS: {value:.3f} m',font=small,fill='black')
        draw.line((20,top+653,127,top+653),fill='black',width=4);draw.text((140,top+642),'1 km | identical physical/rendering scale across this row',font=small,fill='black')
    plate=out/'join_review.png';page.save(plate)
    record=dict(status='SOURCE_JOIN_REVIEW_NOT_TERRAIN',plate_sha256=sha(plate),join_receipt_sha256=sha(src/'READBACK.json'),source_receipt_sha256=sha(atlas/'READBACK.json'),
        inspector_sha256=sha(__file__),renderer_sha256=sha(RD.__file__),independent_checks=dict(positive_supplied_drops=True,minimum_drop_m=float(actual.min()),held_datum_exact=True,every_interior_cell_has_lower_neighbour=True),zero_epsilon_fill=depths,
        layout_count=1,terrain_attempts=0,author_review='pending',limitations=['Numerical source-only atlas, not a proposed geographic arrangement.','Complete source feature transport, source attribution, novelty and full Cëaroi transfer remain separate gates.'])
    with (out/'READBACK.json').open('x',encoding='utf-8') as f:json.dump(record,f,indent=2);f.flush();os.fsync(f.fileno())
    print(json.dumps(dict(plate=str(plate),checks=record['independent_checks'],fill=depths)),flush=True)


if '--join-review' in sys.argv:
    inspect_join_review()
    raise SystemExit(0)
'''
body=raw.decode('utf-8');needle="if '--adaptation' in sys.argv:"
assert body.count(needle)==1;body=body.replace(needle,addition+'\n'+needle)
before={n.name:ast.dump(n) for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)}
after={n.name:ast.dump(n) for n in ast.parse(body).body if isinstance(n,ast.FunctionDef)}
assert all(after[k]==v for k,v in before.items())
body='# REUSE CHECK v9: saved source-join review only; see make_earth_source_inspection_v9.py.\n'+body
p=here/'_scratch/earth_source_inspection_20261031_v9.py';data=body.encode('utf-8')
if p.exists():assert p.read_bytes()==data
else:p.write_bytes(data)
print(p.name,hashlib.sha256(data).hexdigest())
