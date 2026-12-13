"""Read the two saved candidates, verify C-002 and compose its author review plate."""
import hashlib
import json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from world_model.obligations import declared
from world_model.evidence.wa33.common import dispatch, write


def read(p):
    return json.loads(p.read_bytes())


def identity(p):
    return dict(bytes=p.stat().st_size, sha256=hashlib.sha256(p.read_bytes()).hexdigest())


def main(a):
    assert declared.record()['declaration']['no_world_region']
    d = Path(__file__).resolve().parent
    new = d/'candidate_r1/out'
    prev = d.parent/'fr02/candidate_r1/out'
    assert read(new/'COMPLETE.json')['required_checks_passed'] and read(new/'CHECKS.json')['all_required_checks_passed']
    assert read(new/'DISPLAY.json')['f3_unequal_pixels'] == 0
    stages = read(new/'STEPS.json')
    assert [s['update'] for s in stages] == list(range(1,25))
    assert all(s['checkpoint']['physical_and_rng_readback_exact'] for s in stages)
    latest = new/'LATEST-COMPLETE-50m.npz'
    assert stages[-1]['checkpoint']['identity'] == identity(latest)
    assert all(r['reaches_west_receiver'] for r in read(new/'CONNECTIONS.json')['candidate'])
    with np.load(new/'INITIAL-FULL.npz') as start, np.load(latest) as final, np.load(new/'SURFACES.npz') as surfaces, np.load(prev/'SURFACES.npz') as parent, np.load(prev/latest.name) as historical:
        z0 = start['bedrock']+start['cover']
        z1 = final['bedrock_m']+final['cover_m']
        mask = start['fixed']
        assert mask.sum() == 12510 and z1.shape == (769,769)
        for name in ('fixed','outlets'):
            np.testing.assert_array_equal(start[name],final[name])
            np.testing.assert_array_equal(start[name],historical[name])
        np.testing.assert_array_equal(z0[mask],z1[mask])
        np.testing.assert_array_equal(z0[mask],(historical['bedrock_m']+historical['cover_m'])[mask])
        np.testing.assert_array_equal(z0[64:-64,64:-64],parent['baseline'])
        np.testing.assert_array_equal(surfaces['baseline'],parent['baseline'])
        np.testing.assert_array_equal(surfaces['candidate'],z1[64:-64,64:-64])
        assert not np.array_equal(surfaces['candidate'],parent['candidate'])
    out = a.out/'C-002-REVIEW.png'
    canvas = Image.new('RGB',(1360,1320),'#f6f7f4')
    draw = ImageDraw.Draw(canvas)
    face='C:/Windows/Fonts/arial.ttf'
    large=ImageFont.truetype(face,26)
    small=ImageFont.truetype(face,18)
    def label(x,y,text,font=small):
        draw.text((x,y),text,font=font,fill='#182b28')
    label(24,16,'Canyon and mesa   /   C-002 terrain review',large)
    label(24,59,'Do the side walls look less scalloped while the tributaries retain their dendritic branching?')
    for x,src,title in [(24,prev,'C-001   /   Raw structural starting block'),(695,new,'C-002   /   Complete inherited valley body')]:
        label(x,104,title)
        with Image.open(src/'CANDIDATE-FULL-50m.png') as im:
            assert im.size==(641,641)
            canvas.paste(im,(x,139))
        draw.line((x,799,x+100,799),fill='#182b28',width=3)
        label(x+110,786,'5 km')
    label(24,835,'Approved F3 reference   /   26 by 22 km')
    with Image.open(new/'F3-UNCHANGED.png') as im, Image.open(prev/'F3-UNCHANGED.png') as old:
        assert im.size==(520,440) and im.convert('RGB').tobytes()==old.convert('RGB').tobytes()
        canvas.paste(im,(24,868))
    for n,line in enumerate(['Both canyon panels show the same 32 by 32 km window.',
            'Local manufactured grid: 0 to 32 km on both axes.',
            'No geographic latitude or longitude is assigned.',
            'One native 50 m sample per pixel on all three panels.',
            'The colours and shaded relief use the approved F3 display.',
            'Upright orientation, physical scale and lighting are unchanged.',
            'Only the starting bedrock and soil differ between canyon runs.',
            'Both used 24 updates with identical mechanics and seeds.']):
        label(574,894+n*39,line)
    canvas.save(out)
    write(a.out/'READBACK.json',dict(passed=True,steps=len(stages),protected=int(mask.sum()),
          same_f3_pixels=True,same_initial_crop_as_fr02_before=True,unchanged_masks=True,
          saved_final_crop_exact=True,route_witnesses=2,plate=identity(out),checkpoint=identity(latest)))


if __name__ == '__main__':
    dispatch(main)
