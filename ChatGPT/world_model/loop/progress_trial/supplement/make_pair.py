"""One supplemental controlled pair using the selected sector of the saved C-005 surface."""
from pathlib import Path
import json
import secrets
import sys
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import binary_dilation, distance_transform_edt

TARGET = Path(__file__).resolve().parent
sys.path.insert(0, str(TARGET.parent))
from make_fixtures import E, L, HEADS, bench, bench_floor, digest, guides, junction, paint, paths, read, route, save_json

def main():
    keyfile = TARGET/'fixture-key.json'
    if keyfile.exists():
        raise SystemExit('Frozen supplemental pair already exists')
    source = E/'c00509/candidate_r1/out/LATEST-COMPLETE-50m.npz'
    with np.load(source) as f, np.load(junction) as j:
        z = f['bedrock_m'] + f['cover_m']
        rec,ports,fixed = f['hydraulic_receiver'],f['outlets'],f['fixed']
        corridor = j['corridor']
        wall = (j['cap']-j['source_bed']>8)&~corridor&~fixed
        age = json.loads(str(f['metadata']))['time_years']
    receipt = read(source.parent/'STEPS.json')[-1]
    assert age == receipt['time_years'] == 108000
    assert digest(source) == receipt['checkpoint']['identity']['sha256']
    protected = fixed.copy()
    protected[515:561,384] = True
    for h in HEADS+[int((y+3200)//50*z.shape[1]+(32900+3200)//50) for y in (18100,23700)]:
        protected.flat[route(rec.ravel(),h,ports)] = True
    protected = binary_dilation(protected,iterations=1)
    # Select by editable wall coverage after excluding protected routes and surroundings.
    # The first coverage preflight measured only 192 editable cells in the selected sector.
    # Preserve that unused sheet under preflight. No reviewer saw it.
    size = 192
    coverage = wall & ~protected
    _, x0, y0 = max((int(coverage[y:y+size,x:x+size].sum()), x, y)
                     for y in range(80,475,16) for x in range(64,500,16))
    crop = np.s_[y0:y0+size,x0:x0+size]
    footprint = np.zeros_like(fixed)
    footprint[crop]=True
    editable = wall & ~protected & footprint
    weight = np.clip(distance_transform_edt(editable)/3,0,1)
    # Quantize a broad 600 x 900 m block average to 120 m layers.
    # Result is a deliberately coarse field with rectilinear platforms and scarps.
    grid = z.copy()
    for y in range(y0,y0+size,12):
        for x in range(x0,x0+size,18):
            section=np.s_[y:min(y+12,y0+size),x:min(x+18,x0+size)]
            grid[section] = round(float(np.mean(z[section]))/120)*120
    shift=(grid-z)*weight
    parent = z+shift
    candidate = z+.04*shift
    tag=secrets.token_hex(5)
    side=secrets.choice(['A','B'])
    packet=TARGET/'blind'/(tag+'.png')
    payload=TARGET/'evidence'/(tag+'.npz')
    packet.parent.mkdir(exist_ok=True)
    payload.parent.mkdir(exist_ok=True)
    np.savez_compressed(payload,parent_z=parent,candidate_z=candidate,receiver_cells=np.array([],dtype=int),receiver_values=np.array([],dtype=int))
    with np.load(payload) as reloaded:
        parent,candidate = reloaded['parent_z'],reloaded['candidate_z']
    assert np.array_equal(z[protected],parent[protected]) and np.array_equal(z[protected],candidate[protected])
    parent_routes=paths(rec,ports,corridor)
    candidate_routes=paths(rec,ports,corridor)
    assert parent_routes==candidate_routes
    assert bench(parent)==bench(candidate)==bench_floor
    # Zoom every panel by the same 2x nearest-neighbour factor, 25 m/display pixel.
    canvas=Image.new('RGB',(1266,899),'#ebe9e0')
    draw=ImageDraw.Draw(canvas)
    order=[candidate,parent] if side=='A' else [parent,candidate]
    for i,surface in enumerate(order):
        x=143+i*612
        draw.text((x,13),('A','B')[i],fill='black')
        panel=paint(surface[crop][::-1]).resize((2*size,2*size),Image.Resampling.NEAREST)
        canvas.paste(panel,(x,36))
    for i,p in enumerate(guides):
        x=13+420*i
        path=L/'canyon_references'/p['panel_file']
        assert digest(path)==p['sha256']
        draw.text((x,449),'Earth guide '+str(p['panel']),fill='black')
        with Image.open(path) as rim:
            canvas.paste(rim.resize((rim.width*2,rim.height*2),Image.Resampling.NEAREST),(x,477))
    canvas.save(packet)
    metric_mask=editable[:,1:-1]
    differences=[float(np.abs(np.diff(s,2,axis=1))[metric_mask].mean()) for s in (parent,candidate)]
    v=dict(kind='supplemental_gain',candidate_side=side,designed_progress=True,expected='pass',age_years=age,
           head_count=len(HEADS),lost=[],changed_terminal_heads=[],fixed_exact=True,bench_parent_m=bench(parent),
           bench_candidate_m=bench(candidate),bench_minimum_m=bench_floor,parent_routes=parent_routes,candidate_routes=candidate_routes,
           changed_cells=int(np.count_nonzero(parent!=candidate)),mean_wall_second_difference_m=differences,sheet_sha256=digest(packet),
           fixture_sha256=digest(payload),crop_xywh=[x0,y0,size,size],native_spacing_m=50,display_zoom=2,
           morphology='120 m layers on 600 x 900 m rectangular blocks blended into editable valley flanks')
    k=dict(source=str(source.relative_to(L.parent)),source_sha256=digest(source),junction_sha256=digest(junction),pairs={tag:v})
    save_json(keyfile,k)
    print(tag,side,'connected',sum(h['first_corridor'] is not None for h in parent_routes),'changed',v['changed_cells'],'x differences',differences,'crop',v['crop_xywh'])
if __name__=='__main__':main()


