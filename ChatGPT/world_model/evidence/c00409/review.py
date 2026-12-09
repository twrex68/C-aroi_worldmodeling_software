"""Independently compare retained checkpoints, native review images and the F3 reference."""
from pathlib import Path
import json
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from world_model.obligations import declared
from world_model.safe_io import file_identity
from world_model.evidence.wa33.common import dispatch,write


def read(path):
    return json.loads(path.read_bytes())


def main(a):
    assert declared.record()['declaration']['no_world_region']
    d=Path(__file__).resolve().parent
    parent=d.parent/'c00309'
    old=parent/'finish_r4/out'
    new=d/'candidate_r2/out'
    name='LATEST-COMPLETE-50m.npz'
    c3=read(old/'STEPS.json')
    c4=read(new/'STEPS.json')
    assert c3[:20]==c4[:20] and len(c3)==len(c4)==24
    assert [s['update'] for s in c4]==list(range(1,25))
    assert [s['wall']['seed'] for s in c3]==[s['wall']['seed'] for s in c4]
    assert read(parent/'finalreview_r1/out/READBACK.json')['checkpoint']==file_identity(old/name)
    assert read(new/'COMPLETE.json')['passed']
    import subprocess
    gis=read(parent/'LAST-TWO.json')['gis_python']
    subprocess.run([gis,'-B',str(d/'reference.py'),str(a.root),str(a.out)],check=True)
    fields=[]
    for directory,steps in ((old,c3),(new,c4)):
        assert steps[-1]['time_years']==108000 and steps[-1]['checkpoint']['identity']==file_identity(directory/name)
        assert all(s['checkpoint']['physical_and_rng_readback_exact'] for s in steps)
        assert read(directory/'DISPLAY.json')['f3_unequal_pixels']==0
        routes=read(directory/'CONNECTIONS.json')['candidate']
        assert len(routes)==2 and all(r['reaches_west_receiver'] for r in routes)
        with np.load(directory/name) as f, np.load(directory/'SURFACES.npz') as s:
            z=f['bedrock_m']+f['cover_m']
            np.testing.assert_array_equal(z[64:-64,64:-64],s['candidate'])
            fields.append((z,f['fixed'],f['outlets']))
    (z0,mask,ports),(z1,m1,p1)=fields
    assert mask.sum()==12510
    np.testing.assert_array_equal(mask,m1)
    np.testing.assert_array_equal(ports,p1)
    np.testing.assert_array_equal(z0[mask],z1[mask])
    crop=np.s_[64:-64,64:-64]
    free=~mask[crop]
    delta=np.abs((z1-z0)[crop])[free]
    assert delta.max()>1 and np.isfinite(delta).all()
    def grades(z):
        gy,gx=np.gradient(z,50.)
        return np.hypot(gx,gy)[crop][free]
    g0,g1=grades(z0),grades(z1)
    steep=g0>=.8
    stats=dict(editable_samples=int(free.sum()),share_changed_over_1m=float(np.mean(delta>1.)),
               median_height_change_abs_m=float(np.median(delta)),p95_height_change_abs_m=float(np.percentile(delta,95)),
               steep_parent_samples=int(steep.sum()),steep_median_grade=[float(np.median(g[steep])) for g in (g0,g1)])
    canvas=Image.new('RGB',(1360,1320),'#f6f7f4')
    draw=ImageDraw.Draw(canvas)
    def label(x,y,msg,size=19):
        draw.text((x,y),msg,font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',size),fill='#182b28')
    label(24,16,'Canyon slopes   /   C-003 and C-004 at 108,000 years',30)
    label(24,63,'Same first 90,000 years. C-004 changes incision on steep beds during the final 18,000 years.')
    for x,src,caption in ((24,old,'C-003   /   Approved as progress'),(695,new,'C-004   /   Material-dependent incision')):
        label(x,104,caption)
        with Image.open(src/'CANDIDATE-FULL-50m.png') as im:
            assert im.size==(641,641)
            canvas.paste(im,(x,139))
            detail=im.crop((280,220,408,348)).resize((256,256),Image.Resampling.NEAREST)
            canvas.paste(detail,(574 if x==24 else 878,912))
        draw.line((x,799,x+100,799),fill='#182b28',width=3)
        label(x+110,786,'5 km')
    label(24,833,'Approved F3 reference   /   Original scale')
    with Image.open(new/'F3-UNCHANGED.png') as im, Image.open(old/'F3-UNCHANGED.png') as ref:
        np.testing.assert_array_equal(np.asarray(im.convert('RGB')),np.asarray(ref.convert('RGB')))
        canvas.paste(im,(24,868))
    label(574,833,'Matched bank detail   /   6.4 km across, enlarged 2x')
    label(574,879,'C-003')
    label(878,879,'C-004')
    label(574,1194,'Detail starts 14 km from the left and 11 km from the top.')
    label(574,1234,'Upper panels cover 32 km at one 50 m sample per pixel.')
    label(574,1274,'Both use the same lighting and elevation colours as F3.')
    out=a.out/'C-004-REVIEW.png'
    canvas.save(out)
    with Image.open(out) as im:
        for x,src in ((24,old),(695,new)):
            with Image.open(src/'CANDIDATE-FULL-50m.png') as orig:
                assert im.crop((x,139,x+641,780)).tobytes()==orig.convert('RGB').tobytes()
    write(a.out/'READBACK.json',dict(passed=True,age_years=[108000,108000],steps=[24,24],
           shared_history_updates=20,protected_heights=int(mask.sum()),route_witnesses_per_candidate=2,
           native_panels_pixel_exact=True,same_f3=True,metrics=stats,plate=file_identity(out)))

if __name__=='__main__':
    dispatch(main)
