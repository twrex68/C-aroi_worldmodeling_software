"""One saved-array R117 comparison, no regeneration or replacement layout.

REUSE CHECK: extend render_local_headroom_review_20261112.py with the existing
house renderer and retained independent routing. Preserve common tint/light,
explicit 2x shading, full context and physical scales. Analytical overlays
show signed initialization and separately relaxed requested cuts.
"""
import argparse,hashlib,json,traceback,math
from pathlib import Path
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir()
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import binary_erosion
import cearoi_render_v2 as RD
D=Path(__file__).parent
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def saved(folder):
    state=read(folder/'REPORT.json');entry=read(folder/'journal/commit-000001.json');blob=folder/'journal'/entry['blob']['path']
    assert sha(blob)==entry['blob']['sha256']
    with np.load(blob,allow_pickle=False) as f:arrays={k:f[k] for k in f.files}
    return state,arrays,sha(blob)
try:
    state,v,h=saved(D/'candidate_r1/out')
    prior,ov,oh=saved(a.root/'ChatGPT/world_model/evidence/br14/candidate_r1/out')
    verified=read(D/'verify_r1/out/VERIFY.json');assert verified['passed'] and verified['candidate_blob_sha256']==h and verified['prior_blob_sha256']==oh
    with np.load(D/'verify_r1/out/ROUTING.npz') as f:routing={k:f[k] for k in f.files}
    page=Image.new('RGB',(2520,3550),'white');draw=ImageDraw.Draw(page)
    title=ImageFont.truetype('arial.ttf',37);font=ImageFont.truetype('arial.ttf',27);small=ImageFont.truetype('arial.ttf',23)
    text_boxes=[]
    def text(x,y,value,face=font,max_width=None):
        box=draw.textbbox((x,y),value,font=face)
        assert box[0]>=0 and box[1]>=0 and box[2]<2500 and box[3]<3540,(value,box)
        if max_width:assert box[2]-x<max_width,(value,box,max_width)
        draw.text((x,y),value,font=face,fill=(20,25,30));text_boxes.append(dict(text=value,box=list(box)))
    text(35,20,'A1 requested drainage paths: component comparison',title)
    text(35,75,'Manufactured component, 65,536 cells | Nominal 50 m | NOT Lishan/Palantine | Scientific acceptance held')
    text(35,116,'Common house tint; light 315 deg / 45 deg; shading 2x; fixed transfer 0-1; north up; no smoothing.',small)
    text(35,150,'Identical requested initialization, controls, seed and spherical chart. Prior v142 and repaired v143; later cut requests differ.',small)
    xs=(35,870,1705);ys=(210,1160,2110)
    f=state['profile']['metric_frame'];newspan=10512.07*math.radians(f['dlon_deg'])*math.cos(math.radians(f['lat_n']-128*f['dlat_deg']))*256
    def panel(pic,x,y,label,span=newspan,legend=None):
        assert pic.shape==(256,256,3)
        text(x,y,label,max_width=768);top=y+47
        page.paste(Image.fromarray(pic).resize((768,768),Image.Resampling.NEAREST),(x,top))
        draw.rectangle((x,top,x+768,top+768),outline=(60,60,60),width=2)
        for km,offset in ((0,0),(span/2,384),(span,768)):
            px=x+offset;draw.line((px,top+768,px,top+776),fill='black',width=2)
            text(px-(75 if offset==768 else 0),top+778,f'{km:.2f}',small)
        text(x+265,top+811,'Local east (km)',small)
        scale=2/span*768
        draw.rectangle((x+18,top+695,x+190,top+750),fill='white')
        draw.line((x+35,top+737,x+35+scale,top+737),fill='black',width=4)
        text(x+63,top+700,'2 km',small)
        if legend:
            values,colors=legend
            for i,(value,color) in enumerate(zip(values,colors)):
                px=x+i*250;draw.rectangle((px,top+851,px+28,top+875),fill=tuple(color))
                text(px+38,top+847,value,small)
    def terrain(arr,key):
        pic=RD.render(arr[key],.05,exag=2,shade_transfer=(0.,1.))
        pic[arr['authored_fixed']]=[225,30,155]
        return pic
    def drainage(arr,area):
        pic=np.full(arr['height_m'].shape+(3,),245,np.uint8)
        pic[area>=.1]=[30,90,180];pic[arr['authored_fixed']]=[225,30,155];pic[arr['outlets']]=[10,200,220]
        mask=routing['common_measurement_mask'];pic[mask&~binary_erosion(mask)]=[30,30,30]
        return pic
    def colorize(field,stops,colors):
        return np.stack([np.interp(field,stops,np.array(colors)[:,k]) for k in range(3)],axis=-1).round().astype(np.uint8)
    panel(terrain(ov,'height_m'),xs[0],ys[0],'1. Held v142 final',newspan)
    panel(terrain(v,'initial_m'),xs[1],ys[0],'2. Repaired v143 initialization')
    panel(terrain(v,'height_m'),xs[2],ys[0],'3. Repaired v143 final')
    panel(drainage(ov,routing['prior_final_area_km2']),xs[0],ys[1],'4. Held v142 raw drainage',newspan)
    panel(drainage(v,routing['final_area_km2']),xs[1],ys[1],'5. Repaired v143 raw drainage')
    panel(terrain(v,'requested_carved_m'),xs[2],ys[1],f"6. Requested cuts ({verified['stage_routing']['requested_carved']['interior_sinks']} raw pits)")
    signed=[(40,85,165),(250,250,240),(190,70,35)];cutcolors=[(255,255,240),(245,175,85),(100,25,70)]
    cap=state['profile']['connectivity']['max_initial_adjustment_m'];cutmax=.55*state['generation']['targets']['relief_1km_mw_m']
    panel(colorize(v['initial_m'].astype(float)-v['baseline_m'],[-cap,0,cap],signed),xs[0],ys[2],
        '7. Initial displacement from baseline',legend=([f'-{cap:.2f} m','0 m',f'+{cap:.2f} m'],signed))
    panel(colorize(v['initial_m'].astype(float)-v['requested_carved_m'],[0,cutmax/2,cutmax],cutcolors),xs[1],ys[2],
        '8. Requested total cut',legend=(['0 m',f'{cutmax/2:.2f} m',f'{cutmax:.2f} m'],cutcolors))
    panel(colorize(v['cut_bound_adjustment_m'],[0,cutmax/2,cutmax],cutcolors),xs[2],ys[2],
        '9. Requested cut relaxed by constraint',legend=(['0 m',f'{cutmax/2:.2f} m',f'{cutmax:.2f} m'],cutcolors))
    current=verified['stage_routing']['final'];previous=verified['stage_routing']['prior_final']
    measures=state['measurements']['final']
    lines=[
        'Magenta: manufactured fixed channel. Cyan: receiving boundary. Blue: raw contributing area >=0.1 km2 (display threshold).',
        'Black: common measurement boundary. Full component: 12.8 km north-south, 12.794 km east-west. Numerical chart near 38N, 0E.',
        f"Final: all 65,536 cells drain; 1,274 fixed cells exact; maximum cut {verified['maximum_total_cut_m']:.2f} m; no final conditioning raises.",
        f"Requested dissection: 65 pits. Path selection relaxes {verified['cut_relaxed_cells']:,} cuts and cancels {verified['completely_cancelled_cut_cells']:,} entirely.",
        f"Requested cut volume retained: {100*verified['realized_fraction_of_requested_cut_volume']:.2f}% (prior 62.92%). Initial RMS retained: {100*verified['retained_perturbation_rms_ratio']:.2f}%.",
        f"East-west channel edges: prior {100*previous['channel_east_west_fraction']:.2f}%, now {100*current['channel_east_west_fraction']:.2f}%. Longest straight continuation: 3.25 -> {current['channel_straight_remaining_m_p50_p90_max'][2]/1000:.2f} km.",
        f"Final measures: median slope {measures['slope_p50_deg']:.3f} deg; 90th slope {measures['slope_p90_deg']:.3f} deg; 1 km relief {measures['relief_1km_mw_m']:.3f} m.",
        f"Roughness exponent {measures['structure_hurst']:.3f} is inside observed 0.421-0.730. All four scalar ranges overlap; this does not certify morphology/novelty.",
        'Panel 9 relaxes proposed cuts within the initial surface. Numerical paths are not authored rivers. Full-size execution remains held.',
        'Review: are the horizontal terraces resolved while retaining appropriate district structure?'
    ]
    for i,line in enumerate(lines):text(35,3090+42*i,line,small)
    target=a.out/'REVIEW.png';assert not target.exists();page.save(target)
    (a.out/'RENDER.json').write_text(json.dumps(dict(layouts=1,image_sha256=sha(target),candidate_blob_sha256=h,prior_blob_sha256=oh,
        renderer_sha256=sha(Path(__file__)),house_renderer_sha256=sha(Path(RD.__file__)),width=page.width,height=page.height,
        text_boxes=text_boxes,shade_transfer=[0.,1.],shade_exaggeration=2.,north_up=True,scientific_acceptance=False),indent=2)+'\n',encoding='utf-8')
except Exception:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
