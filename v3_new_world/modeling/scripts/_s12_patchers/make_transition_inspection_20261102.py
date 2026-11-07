"""REUSE CHECK: inspector24 matched-scale six-reference/context renderer.
Add opt-in shared-boundary before/after inset; default display is unchanged.
No terrain modification, new renderer or scientific acceptance threshold.
"""
import ast
from pathlib import Path
p=Path(__file__).resolve().parents[1];s=(p/'_scratch/earth_source_inspection_20261031_v24.py').read_text(encoding='utf-8')
start=s.index('def inspect_distinct_context():');end=s.index('\ndef inspect_fine25_pilot_review():',start)
b=s[start:end]
def change(old,new):
 global b
 assert b.count(old)==1,old[:60]
 b=b.replace(old,new)
change("    a=ap.parse_args();src=Path(a.target_context_review);ctx=Path(a.context);out=Path(a.out);out.mkdir()", "    ap.add_argument('--transition-support')\n    a=ap.parse_args();src=Path(a.target_context_review);ctx=Path(a.context);out=Path(a.out);out.mkdir()")
change("    increment=z-base;free=owner>0;g=G.sheet_geom('lp',frame=q['frame']);h,w=z.shape", """    increment=z-base;free=owner>0;g=G.sheet_geom('lp',frame=q['frame']);h,w=z.shape
    transition=None
    if a.transition_support:
      tr=read(Path(a.transition_support)/'READBACK.json');sp=Path(a.transition_support)/'support.npz'
      assert sha(sp)==tr['payload_sha256']==r['support_sha256']
      with np.load(sp) as d:transition={k:d[k] for k in ('baseline_m','neighbor','old_context_owner','core_owner')}
      assert np.array_equal(z[transition['core_owner']>0],transition['baseline_m'][transition['core_owner']>0])""")
change("      'Six rows: sampled Earth input (left), actual target surface (right). Cyan = complete protected core; grey = other ownership.',", "      ('Six rows: sampled Earth input / placed surface. Cyan = compared ownership; grey = other ownership. Guadalete is retained context.' if transition else 'Six rows: sampled Earth input (left), actual target surface (right). Cyan = complete protected core; grey = other ownership.'),")
change("      'Right: complete editable domain + 1-km fixed context; lower panels show the most correlated reused-donor pairs.']):", "      ('Right: whole pilot + neighbor; orange = old shared boundary, cyan = held cores. Below: accepted / new boundary context.' if transition else 'Right: complete editable domain + 1-km fixed context; lower panels show the most correlated reused-donor pairs.')] ):")
change("      for i,p in enumerate(plan['placements'][:6]):", "      for i,p in enumerate(r.get('review_placements',plan['placements'][:6])):")
change("    shown=sorted(selected,key=lambda x:x['correlation'],reverse=True)[:2]", """    shown=sorted(selected,key=lambda x:x['correlation'],reverse=True)[:2]
    if transition:
      from scipy import ndimage
      new=transition['neighbor'];old=transition['old_context_owner']>0
      boundary=(old&ndimage.binary_dilation(new,np.ones((3,3),bool)))|(new&ndimage.binary_dilation(old,np.ones((3,3),bool)))
      cores=transition['core_owner']>0;outline=cores&~ndimage.binary_erosion(cores)
      rgb[outline[y0:y1,x0:x1]]=[0,210,220];rgb[boundary[y0:y1,x0:x1]]=[255,100,30]
      page.paste(Image.fromarray(rgb).resize(pic.size,Image.Resampling.NEAREST),(920,170))
      eligible=[p for p in r['review_placements'] if np.any(new[p['bbox_yxyx'][0]:p['bbox_yxyx'][1],p['bbox_yxyx'][2]:p['bbox_yxyx'][3]]) and p['unit_id']<=plan['retained_placement_count']]
      chosen=max(eligible,key=lambda p:next(v['new_cells'] for v in r['comparisons'] if v['unit_id']==p['unit_id']))
      a0,a1,b0,b1=chosen['bbox_yxyx'];sl=np.s_[a0:a1,b0:b1]
      draw.text((920,1810),f'Shared-boundary detail: {chosen["reference_id"]}, unit {chosen["unit_id"]}',font=font,fill='black')
      for col,(label,values) in enumerate((('Accepted pilot + held neighbor',transition['baseline_m']),('Placed transition BEFORE drainage fit',z))):
        arr=values[sl];detail=RD.render(arr,.025,exag=2.,shade_transfer=(0.,1.));detail[boundary[sl]]=[255,100,30]
        page.paste(Image.fromarray(detail).resize((540,540),Image.Resampling.NEAREST),(920+590*col,1890))
        draw.text((920+590*col,1850),label,font=small,fill='black')
      draw.text((920,2460),'Both panels: same ~5.875-km extent, height colors and lighting; orange line is computational.',font=small,fill='black')
      draw.text((920,2500),'Remaining outer fine/coarse boundary is temporary. Drainage fitting has not run.',font=small,fill='black')
      draw.text((920,2550),'Question: does the added terrain continue valleys and interfluves across the marked',font=small,fill='black')
      draw.text((920,2580),'boundary while retaining the reference variety?',font=small,fill='black')
      shown=[]""")
new=s[:start]+b+s[end:]
funcs=lambda t:{n.name:ast.dump(n) for n in ast.parse(t).body if isinstance(n,ast.FunctionDef)}
aa,bb=funcs(s),funcs(new);assert {k for k in aa if aa[k]!=bb[k]}=={'inspect_distinct_context'}
(p/'_scratch/earth_source_inspection_20261031_v25.py').write_text(new,encoding='utf-8',newline='\n')
print('Inspector25 opt-in transition panel; inherited methods unchanged')
