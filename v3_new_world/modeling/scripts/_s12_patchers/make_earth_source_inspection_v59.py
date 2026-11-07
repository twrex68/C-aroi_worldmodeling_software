"""Reuse inspector58 connected-proposal layout for the saved actual-grid fit.
Actual fitted heights are shaded continuously. Registered source means and
scientific imagery remain paired; closed depressions are explicitly marked.
"""
from pathlib import Path
import ast
p=Path(__file__).resolve().parents[1];old=(p/'_scratch/earth_source_inspection_20261031_v58.py').read_text(encoding='utf-8')
node=next(n for n in ast.parse(old).body if isinstance(n,ast.FunctionDef) and n.name=='inspect_connected_proposal');new=ast.get_source_segment(old,node)
def replace(a,b):
 global new
 assert new.count(a)==1,(a,new.count(a));new=new.replace(a,b)
replace('def inspect_connected_proposal():','def inspect_fitted_connected():')
replace("('connected-proposal','check','references','eligibility','control','out')","('fitted-connected','check','references','eligibility','control','out','fit','sampling','readback')")
replace('src=Path(a.connected_proposal)','src=Path(a.fitted_connected)')
replace("with np.load(src/'observed_guidance.npz') as f:field={k:f[k] for k in f.files}","""with np.load(Path(a.sampling)/'target_guidance.npz') as f:field={k:f[k] for k in f.files}
    fitread=read(Path(a.fit)/'READBACK.json');diag=read(Path(a.readback)/'READBACK.json');fitinput=read(Path(a.fit)/'INPUTS.json')
    assert sha(Path(a.fit)/'fitted.npz')==fitread['payload_sha256']==diag['fit_sha256']
    with np.load(Path(a.fit)/'fitted.npz') as f:fitted=f['height_m']
    assert sha(Path(a.readback)/'comparisons.npz')==diag['comparison_sha256']
    with np.load(Path(a.readback)/'comparisons.npz') as f:depth=f['spill_depth_m']
    field['origin_yx']=np.array([0,0]);r['target_bbox_yxyx']=fitinput['window_yxyx']""")
replace("with np.load(src/'branch_graph.npz') as f:graph={k:f[k] for k in f.files}","""with np.load(src/'branch_graph.npz') as f:graph={k:f[k] for k in f.files}
    graph['coordinates_yx']=field['graph_yx']""")
start=new.index('    def reference_view(u,box):');end=new.index("    page=Image.new",start)
new=new[:start]+'''    source_means={}
    for u in comp['units']:
        path=Path(a.sampling)/('source_%02d.npz'%u['unit_id']);receipt=read(path.with_suffix('.json'));assert sha(path)==receipt['payload_sha256']
        with np.load(path) as f:source_means[u['unit_id']]=f['sampled_m']
    def reference_view(u,box):
        y0,y1,x0,x1=box;means=source_means[u['unit_id']];known=np.isfinite(means)
        nearest=ndimage.distance_transform_edt(~known,return_distances=False,return_indices=True);height=means[tuple(nearest)]+u['datum_shift_m']
        rgb=RD.render(height,.025,exag=2.,shade_transfer=(0.,1.))[1:-1,1:-1][y0:y1,x0:x1].copy()
        ok=ndimage.binary_erosion(known,np.ones((3,3),bool))[1:-1,1:-1][y0:y1,x0:x1];rgb[~ok]=[225,225,225]
        xy=field['target_xy_m'][y0:y1,x0:x1];local=xy[...,::-1]/np.array([-25.,25.]);native=(local-np.array(u['shift_yx']))@np.array(u['rotation']);sy,sx=np.rint(native).astype(int).transpose(2,0,1);z,_=banks[u['reference_id']]
        inside=(sy>=0)&(sx>=0)&(sy<z.shape[0])&(sx<z.shape[1]);photo=np.full(sy.shape+(3,),225,np.uint8);photo[inside]=photos[u['reference_id']][sy[inside],sx[inside]]
        return rgb,photo,ok
    valid=field['valid'];nearest=ndimage.distance_transform_edt(~valid,return_distances=False,return_indices=True)
    guidance=RD.render(fitted[tuple(nearest)],.025,exag=2.,shade_transfer=(0.,1.));guidance[~valid]=[242,242,242]
''' +new[end:]
replace('Connected GIS arrangement in Cearoi | proposal for height fitting, NOT finished terrain','Cearoi fitted candidate | detail review; drainage RED and final novelty unresolved')
replace('Six observed landscapes; five whole-tributary replacements. Connected source valleys and ridges keep their measured shape.','Actual retained target cells <=25 m. Six observed landscapes joined through their measured gradients; accepted outlet height unchanged.')
replace('Each patch is shaded from its own GIS slopes. Magenta = unfitted joins; this view does not hide them as finished terrain.','Continuous fitted surface: magenta = source boundaries; blue = closed depressions, deepest 27.94 m. No fill applied.')
replace("display=guidance.copy();display[contact]=[220,30,150];scale=", "display=guidance.copy();wet=depth>1e-7;display[wet]=(.55*display[wet]+.45*np.array([20,90,240])).astype(np.uint8);display[contact]=[220,30,150];scale=")
start=new.index('    for u,color in zip(comp[\'units\'],palette):');end=new.index('    d.line(',start)
new=new[:start]+"    ay,ax=fitinput['anchor_yx'];px,py=20+(ax+.5)*scale,135+(ay+.5)*scale;d.ellipse((px-7,py-7,px+7,py+7),fill='yellow',outline='black',width=2)\n"+new[end:]
replace('complete proposed context','sampled source context')
replace("notes=['Blue: catchment locator, not a fixed boundary.','Red: this proposal inside the approved frame.','Yellow: preserved physical receiving point.','All six references supply known observations.','No Earth gaps reconstructed; no erosion run.','Root and five attachments differ from prior proposal.','Different connections are not final novelty proof.','Joins, banks and physical drainage remain unqualified.']", "notes=['Locator blue: catchment, not a fixed boundary.','Overview blue: closed depressions, not approved lakes.','540 internal D8/Dinf terminal cells remain.','Largest depression: 10.26 km2, depth 27.94 m.','Fine detail survives in supported source interiors.','Broad fitting slopes introduce new local minima.','Recognizable Cordoba source organization remains.','Natural drainage and final novelty are NOT passed.']")
replace('each panel 5.10 x 5.10 km','each panel approximately 5.1 x 5.1 km')
replace("('Earth source before substitution','Proposed source arrangement','Registered scientific imagery')","('Registered Earth source','After gradient fitting','Registered scientific imagery')")
replace('Grey: unavailable or outside proposed context.','Grey: unavailable or outside sampled context.')
replace('Shared 25 m source scale; light 315/45, vertical x2, fixed shade [0,1].','Shared actual grid <=25 m; light 315/45, vertical x2, fixed shade [0,1].')
replace('Question: does this connected arrangement retain the valleys, ridges and variety you want to build on?','Detail review only: are connected valleys, ridges and variety retained after fitting? Drainage still needs repair.')
replace('Review of source organization only. Actual 25 m sampling, natural joins, receiving banks, drainage and final no-copy checks still must pass.','Band metrics alone are not acceptance. New minima and recognizable source patterns remain; complete receiving banks are unqualified.')
replace("status='CONNECTED_PROPOSAL_VIEW_PENDING_INSPECTION'","status='FITTED_CONNECTED_VIEW_PENDING_INSPECTION'")
replace("field_sha256=r['field_sha256'],graph_sha256=r['graph_sha256']","field_sha256=fitread['payload_sha256'],graph_sha256=r['graph_sha256'],independent_fit_readback_sha256=sha(Path(a.readback)/'READBACK.json')")
new+="\n\nif '--fitted-connected' in sys.argv:\n    inspect_fitted_connected();raise SystemExit(0)\n\n"
text=old.replace('def inspect_connected_proposal():',new+'def inspect_connected_proposal():',1)
a={n.name:ast.dump(n) for n in ast.parse(old).body if isinstance(n,ast.FunctionDef)};b={n.name:ast.dump(n) for n in ast.parse(text).body if isinstance(n,ast.FunctionDef)};assert all(b[k]==v for k,v in a.items())
dest=p/'_scratch/earth_source_inspection_20261031_v59.py';assert not dest.exists();dest.write_text(text,encoding='utf-8')
