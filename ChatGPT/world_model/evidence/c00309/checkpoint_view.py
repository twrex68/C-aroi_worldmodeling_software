"""Read-only partial output review. Keep the matched initialization and unequal ages visible."""
from pathlib import Path
import hashlib,json
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from world_model.evidence.wa33.common import dispatch,write
from world_model.evidence.fv32 import map as original
from world_model.obligations import declared
from measures import measurements


def main(a):
    assert declared.record()['declaration']['no_world_region']
    d=Path(__file__).parent; prev=d.parent/'c00209/candidate_r1/out'
    curr=d/'candidate_r2/out'; first=d/'candidate_r1/out'
    stages=json.loads((curr/'STEPS.json').read_bytes())
    receipt=stages[-1]['checkpoint'];k=receipt['completed_updates']
    latest=curr/'LATEST-COMPLETE-50m.npz'
    assert receipt['identity']['sha256']==hashlib.sha256(latest.read_bytes()).hexdigest()
    renderer=original.previous_renderer()
    def render(z):
        z=z[64:-64,64:-64][::-1]
        values=np.stack([z,np.full(z.shape,-9999.)])
        blank=np.zeros(z.shape,bool)
        return original.physical_relief(values,renderer,renderer.palette.paint(values,blank,blank))[0]
    with np.load(first/'INITIAL-FULL.npz') as f, np.load(latest) as l, np.load(prev/'LATEST-COMPLETE-50m.npz') as p, np.load(prev/'INITIAL-FULL.npz') as i, np.load(first/'JUNCTION.npz') as j:
        z0=f['bedrock']+f['cover']; z=l['bedrock_m']+l['cover_m']; zp=p['bedrock_m']+p['cover_m']; orig=i['bedrock']+i['cover']; mask=f['fixed']
        for key in ('fixed','outlets'):
            np.testing.assert_array_equal(f[key],l[key]);np.testing.assert_array_equal(l[key],p[key])
        np.testing.assert_array_equal(z[mask],zp[mask]);assert mask.sum()==12510
        np.testing.assert_array_equal(z[mask],z0[mask])
        m=measurements(j,orig,z0,zp,z,mask)
        m['comparison_updates']=[24,k];m['checkpoint_hash_verified']=True
        write(a.out/'BANKS.json',m)
        views=[render(v) for v in (orig,z0,zp,z)]
        with Image.open(prev/'CANDIDATE-FULL-50m.png') as ref:np.testing.assert_array_equal(np.asarray(ref),np.asarray(views[2]))
    canvas=Image.new('RGB',(1360,1580),'#f6f7f4');draw=ImageDraw.Draw(canvas)
    face='C:/Windows/Fonts/arial.ttf';font=ImageFont.truetype(face,20);large=ImageFont.truetype(face,26)
    def label(x,y,s,face=font):draw.text((x,y),s,font=face,fill='#182b28')
    label(24,16,'Canyon and mesa   /   C-003 partial run',large)
    label(24,61,'Top row compares the same starting time. Bottom row shows the last saved terrain at different ages.')
    for img,(x,y,title) in zip(views,[(24,137,'C-002   /   Initial valley'),(695,137,'C-003   /   Initial valley with tributary cuts'),(24,842,'C-002   /   Completed update 24'),(695,842,f'C-003   /   Verified update {k} of 24')]):
        label(x,y-33,title);canvas.paste(img,(x,y))
    draw.line((24,1510,124,1510),fill='#182b28',width=3);label(134,1495,'5 km')
    label(248,1495,'32 by 32 km per panel. Native 50 m. Original F3 scale, palette and lighting.')
    label(24,1539,'Manufactured canyon, local 0 to 32 km on both axes. No geographic coordinates. Full comparison remains incomplete.')
    canvas.save(a.out/'C-003-CHECKPOINT.png')
if __name__=='__main__': dispatch(main)
