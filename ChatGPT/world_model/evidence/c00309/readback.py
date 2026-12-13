"""Read the two saved candidates, verify C-003 and compose its author review plate."""
import hashlib
import json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from world_model.obligations import declared
from measures import measurements
from world_model.evidence.wa33.common import dispatch, write


def read(p):
    return json.loads(p.read_bytes())


def identity(p):
    return dict(bytes=p.stat().st_size, sha256=hashlib.sha256(p.read_bytes()).hexdigest())


def main(a):
    assert declared.record()['declaration']['no_world_region']
    d = Path(__file__).resolve().parent
    new = d/'candidate_r2/out'
    first = d/'candidate_r1/out'
    prev = d.parent/'c00209/candidate_r1/out'
    assert read(new/'COMPLETE.json')['required_checks_passed'] and read(new/'CHECKS.json')['all_required_checks_passed']
    assert read(new/'DISPLAY.json')['f3_unequal_pixels'] == 0
    stages = read(new/'STEPS.json')
    assert [s['update'] for s in stages] == list(range(1,25))
    assert all(s['checkpoint']['physical_and_rng_readback_exact'] for s in stages)
    latest = new/'LATEST-COMPLETE-50m.npz'
    assert stages[-1]['checkpoint']['identity'] == identity(latest)
    assert all(r['reaches_west_receiver'] for r in read(new/'CONNECTIONS.json')['candidate'])
    with np.load(first/'INITIAL-FULL.npz') as start, np.load(latest) as final, np.load(new/'SURFACES.npz') as surfaces, np.load(prev/'SURFACES.npz') as parent, np.load(prev/latest.name) as historical:
        z0 = start['bedrock']+start['cover']
        z1 = final['bedrock_m']+final['cover_m']
        mask = start['fixed']
        assert mask.sum() == 12510 and z1.shape == (769,769)
        for name in ('fixed','outlets'):
            np.testing.assert_array_equal(start[name],final[name])
            np.testing.assert_array_equal(start[name],historical[name])
        np.testing.assert_array_equal(z0[mask],z1[mask])
        np.testing.assert_array_equal(z0[mask],(historical['bedrock_m']+historical['cover_m'])[mask])
        assert not np.array_equal(z0[64:-64,64:-64],parent['baseline'])
        np.testing.assert_array_equal(surfaces['baseline'],z0[64:-64,64:-64])
        with np.load(first/'JUNCTION.npz') as j, np.load(prev/'INITIAL-FULL.npz') as old0:
            metrics=measurements(j,old0['bedrock']+old0['cover'],z0,historical['bedrock_m']+historical['cover_m'],z1,mask)
            write(a.out/'BANKS.json',metrics)
        np.testing.assert_array_equal(surfaces['candidate'],z1[64:-64,64:-64])
        assert not np.array_equal(surfaces['candidate'],parent['candidate'])
    out = a.out/'C-003-REVIEW.png'
    canvas = Image.new('RGB',(1360,1320),'#f6f7f4')
    draw = ImageDraw.Draw(canvas)
    face='C:/Windows/Fonts/arial.ttf'
    large=ImageFont.truetype(face,26)
    small=ImageFont.truetype(face,18)
    def label(x,y,text,font=small):
        draw.text((x,y),text,font=font,fill='#182b28')
    label(24,16,'Canyon and mesa   /   C-003 terrain review',large)
    label(24,59,'Do side canyons cut through the rim into the main banks, with steeper walls and broader valleys?')
    for x,src,title in [(24,prev,'C-002   /   Inherited main valley'),(695,new,'C-003   /   Tributaries joined to the main valley')]:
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
            'The inherited bedrock shape changes. Initial soil is unchanged.',
            'Both used 24 updates with identical mechanics and seeds.']):
        label(574,894+n*39,line)
    canvas.save(out)
    write(a.out/'READBACK.json',dict(passed=True,steps=len(stages),protected=int(mask.sum()),
          same_f3_pixels=True,initialized_crop_verified=True,unchanged_masks=True,
          saved_final_crop_exact=True,route_witnesses=2,plate=identity(out),checkpoint=identity(latest)))


if __name__ == '__main__':
    dispatch(main)
