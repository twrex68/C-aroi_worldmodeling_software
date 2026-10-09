"""Locate visible forms in the stored pipeline stages, without rerunning production."""
from pathlib import Path
import sys,json,time,hashlib
ROOT=Path(__file__).resolve().parents[3];sys.path.insert(0,str(ROOT/'ChatGPT/.python-packages'));sys.path.insert(0,str(ROOT/'v3_new_world/modeling/scripts'))
import numpy as np
from PIL import Image,ImageDraw
import cearoi_native_geom_v1 as G
import render_audit_v1 as R
RF=ROOT/'v3_new_world/modeling/intermediates/rf1';OUT=ROOT/'ChatGPT/s12v2 audit/experiments/stage_transfer_v1'
CASES=[('kal_torith','20260929_r1',0),('kal_torith','20260929_r1',1),('kethara','20260929_r1',3),('ela_tarem','20260929_r1',7),('ela_tarem','20260929_r1',4),('maris','20260929_v1',0)]
def main():
    OUT.mkdir(exist_ok=False);results=[];start=time.perf_counter()
    for slug,tag,i in CASES:
        rev=json.loads((RF/f'plates_review_{tag}_{slug}'/'review.json').read_text());name,y,x,sz,_=rev['crops'][i].split('|');y,x=int(y),int(x);n=300;y0,x0=y-n//2,x-n//2;sl=np.s_[y0:y0+n,x0:x0+n]
        info=json.loads((RF/f'heights_v17_{tag}_{slug}'/f'{slug}_heights_v17.json').read_text());p=np.load(RF/info['inputs']['partition']/f'{slug}_partition.npz');cl=p['cls'][sl];water=np.isin(cl,[0,1,2])|(p['lake_id'][sl]>0)
        paths=[RF/f'mountain_lem_{tag}_{slug}'/f'{slug}_lem.npy',RF/f'seam_grade_{tag}_{slug}'/f'{slug}_seam_graded.npy',RF/f'glacial_{tag}_{slug}'/f'{slug}_glacial.npy',RF/f'heights_v17_{tag}_{slug}'/f'{slug}_elev_v17.npy',RF/f'drainage_integrity_{tag}_{slug}'/f'{slug}_elev_integrity.npy']
        labels=['D fitted mountains','Seam grading','E glacial','F plains and deltas','Final integrity'];arrays=[np.array(np.load(a,mmap_mode='r')[sl]) for a in paths]
        nt=G.NativeTransform.from_json(RF/f'c1/refit_drymatched_20260918/{slug}/candidate_transform.json');views=[R.physical_crop(z,water,nt,y,x,n) for z in arrays];step=views[0][2];span=views[0][3]
        cv=Image.new('RGB',(2300,612),'#f4f4f2');d=ImageDraw.Draw(cv);d.text((12,8),f'{slug}: {name} | {span:.1f} km square | common 1x neutral lighting | native crop y{y0} x{x0}',font=R.FONT,fill='black')
        records=[]
        for j,((z,w,step,span,A),lab,src) in enumerate(zip(views,labels,paths)):
            cv.paste(R.panel(R.rgb(z,w,step,'gray'),lab,step,span),(j*460,38));m=R.metrics(z,w,step)
            if j:delta=arrays[j]-arrays[j-1];m['change_from_previous']={'max_abs_m':float(np.max(abs(delta[~water]))),'mean_abs_land_m':float(np.mean(abs(delta[~water]))),'changed_land_fraction':float(np.mean(abs(delta[~water])>.01))}
            m['source']=str(src.relative_to(ROOT));m['window_sha256']=hashlib.sha256(arrays[j].tobytes()).hexdigest();records.append(m)
        sid=f'{slug}_{i+1:02d}';cv.save(OUT/f'{sid}_stages.png');meta={'_meta':'stage_transfer_v1; read only, common scale; not an erosion test', 'slug':slug,'crop_yxhw':[y0,x0,n,n],'label':name,'stages':records};np.savez_compressed(OUT/f'{sid}_stages.npz',**{str(j):a for j,a in enumerate(arrays)},water=water,_meta=json.dumps(meta));results.append(meta)
    (OUT/'results.json').write_text(json.dumps({'_meta':'stage_transfer_v1', 'seconds':time.perf_counter()-start,'cases':results},indent=2),encoding='utf-8');print('DONE',time.perf_counter()-start)
if __name__=='__main__':main()
