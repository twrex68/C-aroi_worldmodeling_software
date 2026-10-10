"""Clean diagnostic plate from already verified evolving-state checkpoints."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import carrand_evolution_v2 as pilot
import verify_carrand_evolution_v2 as verifier
from carrand_evolution_v2 import ROOT,PKG,read_bound,load_json,write_new_json
import carrand_bounded_job_v1 as bounded

PROFILE=PKG/'profiles/carrand_evolution_render_v1.json'


def worker(report):
    cfg=load_json(PROFILE)
    for row in cfg['inputs'].values():read_bound(row)
    reference=load_json(read_bound(cfg['inputs']['reference']))
    verified=load_json(read_bound(cfg['inputs']['verification']))
    if not reference['passed'] or not verified['passed']:raise ValueError('Unverified input')
    folder=read_bound(cfg['inputs']['reference']).with_suffix('.work')
    source=load_json(read_bound(cfg['inputs']['source_proof']))
    image=Image.new('RGB',(1510,830),'#f2f0ea');draw=ImageDraw.Draw(image)
    font=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',19)
    small=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',15)
    title=ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf',27)
    draw.text((25,15),'CARRAND SYSTEM | erosion and shoreline integration',fill='#182d34',font=title)
    draw.text((25,52),'Six numerical steps. Bank constraints act during erosion; water and window edges stay fixed. Each pair shares a local colour scale.',fill='#44525a',font=small)
    journal_folder=read_bound(cfg['inputs']['source_proof']).parent/'checkpoints'
    from world_model.checkpoint import CheckpointStore
    entries=CheckpointStore(journal_folder,source['checkpoint_signature'],max_blob_bytes=1024*1024,max_entries=8).recover()
    import io
    for i,(row,entry) in enumerate(zip(reference['result']['windows'],entries)):
        after,_,_=verifier.saved(row,folder)
        with np.load(io.BytesIO((journal_folder/entry['blob']['path']).read_bytes()),allow_pickle=False) as a:
            before=a['z_start'];wet=a['carrand_selected_water']
        x=25+297*i
        draw.text((x,95),row['id'].replace('_',' ').title(),fill='#182d34',font=font)
        lo=float(min(before.min(),after.min()));hi=float(max(before.max(),after.max()))
        for j,z in enumerate((before,after)):
            f=np.clip((z-lo)/max(hi-lo,1),0,1)
            rgb=np.stack((.29+.51*f,.39+.40*f,.31+.39*f),-1)
            gy,gx=np.gradient(z.astype(float));shade=np.clip(.90+(.5*gx-.7*gy)/max(hi-lo,1)*1.8,.55,1.15)
            rgb=np.clip(rgb*shade[...,None],0,1);rgb[wet]=[.16,.39,.49]
            tile=Image.fromarray(np.uint8(rgb*255)).resize((270,270),Image.Resampling.NEAREST)
            y=128+305*j;image.paste(tile,(x,y));draw.text((x,y+274),'Source input' if j==0 else 'After six erosion steps',fill='#44525a',font=small)
        draw.text((x,741),f'{lo:.0f} to {hi:.0f} m local colour range',fill='#44525a',font=small)
    draw.text((25,789),'NUMERICAL PREVIEW | Historical source-field ownership; no full stage rebuild, post-fit, final joins or terrain adoption.',fill='#44525a',font=small)
    path=report.with_name('CARRAND_EVOLUTION_v3.png');image.save(path)
    write_new_json(report,dict(passed=True,plate=pilot.identity(path),inputs=cfg['inputs'],numerical_arrays_changed=False))

if __name__=='__main__':raise SystemExit(bounded.run(__file__,PROFILE,worker,extra_sources=(Path(pilot.__file__),Path(verifier.__file__))))
