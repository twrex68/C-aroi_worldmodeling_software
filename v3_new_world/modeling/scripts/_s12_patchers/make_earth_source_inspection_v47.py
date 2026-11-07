"""Production placement view through the existing six-source seed renderer.
Remove old pilot literals; disclose actual retained frame, outlet and gates.
No new rendering algorithm or terrain modification.
"""
from pathlib import Path
import ast
p=Path(__file__).resolve().parents[1];old=(p/'_scratch/earth_source_inspection_20261031_v46.py').read_text(encoding='utf-8')
start=old.index('def inspect_holistic_seed():');end=old.index("if '--holistic-seed' in sys.argv:",start)
fn=old[start:end]
def change(a,b):
 global fn
 assert fn.count(a)==1,(a,fn.count(a));fn=fn.replace(a,b)
change('def inspect_holistic_seed():','def inspect_production_placement():')
change("ap.add_argument('--holistic-seed',required=True)","ap.add_argument('--production-placement',required=True)")
change('src=Path(a.holistic_seed)','src=Path(a.production_placement)')
change("('seed.npz','seed_sha256'),('support.npz','support_sha256'),('source_context.npz','context_sha256')","('seed.npz','seed_sha256'),('source_context.npz','context_sha256')")
change("      assert sha(src/name)==r[key]","      assert sha(src/name)==r[key]\n    assert sha(Path(r['support_path']))==r['support_sha256']")
change('Connected-landscape GIS seed at 25 m | BEFORE carving; no drainage or final-terrain acceptance','Holistic production placement at 25 m | provisional detail, banks / drainage / novelty still open')
change('Same 5.875-km extent per row, fixed light 315/45, vertical x2, shade [0,1]; row means aligned without relief scaling.','Same sampled footprint within each pair; light 315/45, vertical x2, shade [0,1]. Row means aligned; no relief scaling.')
change('Right: whole context. Blue = 376.75-km2 analysis outline; red = numerical boundary. All interior terrain may evolve.','Right: whole context. Blue = catchment locator, not a fitting edge. Yellow = physical outlet. Red = numerical outer ring.')
change("    page.paste(pic,(940,190));la,lo=g.latlon(0,0);lb,lr=g.latlon(h-1,w-1)","""    page.paste(pic,(940,190));la,lo=g.latlon(0,0);lb,lr=g.latlon(h-1,w-1)
    ay,ax=r['datum_alignment']['anchor_yx'];px,py=940+(ax+.5)*ratio,190+(ay+.5)*ratio
    draw.ellipse((px-6,py-6,px+6,py+6),fill='yellow',outline='black',width=2)""")
change("'5 km | 7,581,136 retained cells; numerical outer ring is 50 m wide.'","f'5 km | {h*w:,} retained cells; outer ring is numerical context.'")
change("'No authored-feature controls intersect this frame.'","'Physical outlet height retained exactly.'")
change("'Old generated demo cores are not height locks.'","'Comparison cores remain free to evolve.'")
change("'Native upstream context checked; fine process'","'No other recorded authored-control overlap.'")
change("'routing and final novelty are still unproven.'","'Fine flow, banks and novelty remain unproven.'")
change("'source patterns must be checked after carving.'","'source patterns are not final novelty evidence.'")
change("'and variety needed to proceed to the bounded carving step?'","'and variety for receiving-bank and connected-fit qualification?'")
change("status='HOLISTIC_SEED_VISUAL_REVIEW_NOT_TERRAIN_ACCEPTANCE'","status='PRODUCTION_PLACEMENT_FIELD_REVIEW_NOT_TERRAIN_ACCEPTANCE'")
change("page=Image.new('RGB',(2400,3000),'white')","page=Image.new('RGB',(2400,4470),'white')")
change("    plate=out/'comparison.png';page.save(plate)","""    # Show repeated organization explicitly, rather than concealing it behind
    # six deliberately separated comparison cores. All terrain subclasses
    # require final no-copy/variety checks as well as source detail retention.
    independent=read(out.parent/'READBACK.json')
    repeat_path=out.parent/'repetition_samples.npz'
    assert sha(repeat_path)==independent['repetition_samples_sha256']
    draw.text((20,2990),'Repeated-landform diagnostic | two placed windows mapped to their shared Earth-source coordinates',font=font,fill='black')
    draw.text((20,3025),'Same 25 m source-coordinate scale within each pair; common owned support only. Plane-removed correlation is descriptive, not a realism score.',font=small,fill='black')
    with np.load(repeat_path) as pairs:
      for i,row in enumerate(independent['repetition_pairs']):
        ident=row['reference_id'];left=20+(i%2)*1180;top=3070+(i//2)*460
        draw.text((left,top),ident.replace('_',' '),font=font,fill='black')
        if 'plane_removed_correlation' not in row:
          draw.text((left,top+42),'Insufficient common owned support; not a novelty pass.',font=small,fill='black');continue
        mask=pairs[ident+'_mask'];hh,ww=mask.shape;ratio=min(450/ww,330/hh)
        for col,key in enumerate(('first','second')):
          arr=pairs[ident+'_'+key];display=np.where(mask,arr-float(arr[mask].mean())+300.,300.)
          rgb=RD.render(display,.025,exag=2.,shade_transfer=(0.,1.));rgb[~mask]=[180,180,180]
          panel=Image.fromarray(rgb).resize((round(ww*ratio),round(hh*ratio)),Image.Resampling.NEAREST)
          page.paste(panel,(left+col*500,top+38))
        draw.text((left,top+380),f'Units {row["first_unit"]} / {row["second_unit"]}; shared footprint {ww*.025:.2f} x {hh*.025:.2f} km',font=small,fill='black')
        draw.text((left,top+412),f'Plane-removed correlation {row["plane_removed_correlation"]:.4f}; variation difference RMS {row["plane_removed_difference_rms_m"]:.2f} m',font=small,fill='black')
    plate=out/'comparison.png';page.save(plate)""")
fn+="\nif '--production-placement' in sys.argv:\n    inspect_production_placement();raise SystemExit(0)\n\n"
marker='def inspect_source_reach_context():';assert old.count(marker)==1
new=old.replace(marker,fn+marker);ast.parse(new)
target=p/'_scratch/earth_source_inspection_20261031_v47.py';assert not target.exists();target.write_text(new,encoding='utf-8');print(target)
