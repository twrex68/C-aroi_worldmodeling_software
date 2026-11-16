"""nf15 diagnosis of three visible defects in the repaired form (author D-20).

1. Blocky notch near the bottom edge: where exactly, and which constructor quantity has that outline.
2. Straight main valley: which cells make it (trunk or forest), and how straight (run lengths, sinuosity).
3. Smooth uplands with sharp crests: fine roughness and crest sharpness by distance from valley floors,
   generated against the five qualified examples, one routine on both.
The form under test comes from OPTIONS.json for this job (default: the D-19 repaired form), seed 20261112.
Writes numbers and one diagnostic picture. No Earth array is written.
"""
import argparse,hashlib,json,sys,traceback
from pathlib import Path
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir();D=Path(__file__).resolve().parent;E=D.parent
sys.path.insert(0,str(E/'bf14'))
read=lambda q:json.loads(q.read_text(encoding='utf-8-sig'));sha=lambda q:hashlib.sha256(q.read_bytes()).hexdigest()
try:
    import numpy as np
    from scipy import ndimage
    from PIL import Image
    import l3_plains_stage_v147 as producer
    from world_model import network_first as nf,reference_use
    cell=50.;EDGES=(0,250,500,1000,2000,1e9);LABELS=('0-250','250-500','500-1000','1000-2000','2000+')
    def above_floor(z):
        k=int(round(3000./cell));floor=ndimage.gaussian_filter(ndimage.minimum_filter(z,size=k,mode='nearest'),k/2.,mode='nearest');return z-np.minimum(floor,z)
    def texture(z):
        r=above_floor(z);low=r<2.;away=ndimage.distance_transform_edt(~low)*cell
        fine=z-ndimage.gaussian_filter(z,150./cell,mode='nearest');lap=ndimage.laplace(z,mode='nearest')/cell**2*1e3      # per km; negative on crests
        gy,gx=np.gradient(z,cell,cell);slope=np.degrees(np.arctan(np.hypot(gy,gx)));out={}
        for lo,hi,label in zip(EDGES[:-1],EDGES[1:],LABELS):
            m=(away>lo)&(away<=hi)&~low
            if m.sum()<200:out[label]=None;continue
            out[label]=dict(fine_roughness_m=float(fine[m].std()),crest_curvature_p01_per_km=float(np.quantile(lap[m],.01)),curvature_rms_per_km=float(np.sqrt(np.mean(lap[m]**2))),
                slope_p10_deg=float(np.quantile(slope[m],.1)),slope_p50_deg=float(np.median(slope[m])))
        return out
    def load(q):
        with np.load(q,allow_pickle=False) as f:return {k:f[k] for k in f.files}
    S=E/'bf14/baseline_r1/out';cfg=read(S/'CONFIG.json');inp=load(S/'INPUTS.npz')
    base,authored,context,ports=(inp[k] for k in ('height_m','authored_fixed','context_fixed','outlets'))
    t=cfg['targets'];c=cfg['construction'];frame=cfg['frame'];R=float(c['max_initial_adjustment_m']);design=float(t['relief_1km_mw_m'])
    _,geometry=producer.district_latlon_geometry(frame,base.shape);distance=producer.district_control_distance(authored,context,frame)
    lower_limit=R+min(.55*t['relief_1km_mw_m'],c['max_cut_m']);noise,_=producer.district_metric_noise(frame,cfg['seed'],t['structure_hurst'])
    options=read(D/'OPTIONS.json').get(a.out.parent.name,{});extra=dict(options.get('construct',dict(channel_relief_share=.6667,channel_profile='saturating',upland_ratio=.65,design_over_relief_target=1.5)))
    settings=dict(design_relief_m=design*extra.pop('design_over_relief_target',1.));settings.update(extra)
    z,stages,rep=nf.construct(base,authored,context,ports,geometry,noise,distance,targets=t,max_raise_m=2*R,max_lower_m=lower_limit,taper_m=cfg['taper_m'],**settings)
    H,W=base.shape;zf=z.astype(float);dz=zf-base;report=dict(passed=True,settings=settings)
    # 1. Notch. Largest jumps of height between east-west neighbours inside the bottom 60 rows, and what else jumps there.
    rows=slice(H-21-60,H-21);jump=np.abs(np.diff(dz[rows],axis=1));jr,jc=np.unravel_index(np.argsort(jump,axis=None)[::-1][:400],jump.shape)
    cols=np.bincount(jc,minlength=W);edges=[int(i) for i in np.argsort(cols)[::-1][:6] if cols[i]>=8]
    fields=dict(upper_minus_base=stages['upper_m'].astype(float)-base,control_distance_m=distance,noise=noise,channel=stages['channel'].astype(float),capped=stages['capped'].astype(float),
        root_level=stages['root_level_m'].astype(float),travel=stages['hillslope_travel_m'].astype(float),drainage_area=np.log10(stages['drainage_area_m2']))
    report['notch']=dict(rows=[H-21-60,H-21],columns_with_most_height_jumps=edges,jump_counts=[int(cols[i]) for i in edges],largest_jump_m=float(jump.max()),
        same_columns_jump_in={k:[float(np.abs(v[rows][:,i+1]-v[rows][:,i]).mean()) for i in edges] for k,v in fields.items()},
        root_level_distinct_values_in_strip=int(np.unique(stages['root_level_m'][rows]).size),
        height_minus_base_by_column_median={str(i):[float(np.median(dz[rows][:,j])) for j in (i-3,i-1,i+1,i+3)] for i in edges})
    # 2. Main valley. Trunk cells are roots that are not fixed; large channels are the top 2 percent of channel cells by area.
    root=stages['root'];fixed=authored|context;trunk=root&~fixed;recv=stages['receiver'].ravel();area=stages['drainage_area_m2'].ravel();ch=stages['channel'].ravel()
    big=ch&(area>=np.quantile(area[ch],.98))
    def runs(mask):
        idx=np.flatnonzero(mask);idx=idx[recv[idx]>=0];d1=recv[idx]-idx;nxt=recv[recv[idx]];ok=nxt>=0;d2=nxt[ok]-recv[idx][ok];same=d1[ok]==d2
        # run length in cells along flow: count consecutive equal steps starting at heads
        lengths=[];seen=set()
        for start in idx:
            if start in seen:continue
            node=start;step=recv[node]-node;n=0
            while recv[node]>=0 and recv[node]-node==step and mask[node]:
                seen.add(node);node=recv[node];n+=1
            lengths.append(n)
        lengths=np.array(lengths)*cell;diag=np.isin(np.abs(d1),(W-1,W+1)).mean()
        return dict(cells=int(mask.sum()),same_direction_share=float(same.mean()) if ok.any() else None,diagonal_step_share=float(diag),
            run_length_m=dict(p50=float(np.median(lengths)),p90=float(np.quantile(lengths,.9)),max=float(lengths.max())))
    ty,tx=np.nonzero(trunk);node=int(np.flatnonzero(authored.ravel())[0]);first=node;path=0.
    while recv[node]>=0 and (trunk.ravel()[recv[node]] or node==first):
        nxt=int(recv[node]);path+=float(np.hypot(nxt//W-node//W,nxt%W-node%W))*cell;node=nxt
    chord=float(np.hypot(node//W-first//W,node%W-first%W))*cell
    report['main_valley']=dict(trunk=dict(runs(trunk.ravel()),path_cells=int(len(ty)),approx_length_over_chord=(path/chord if chord else None),
        row_range=[int(ty.min()),int(ty.max())],col_range=[int(tx.min()),int(tx.max())]) if len(ty) else None,
        large_channels=runs(big),all_channels=runs(ch),cost_contrast=rep['heuristics']['cost_contrast'],noise_std=float(noise.std()),
        noise_cell_to_cell_std=float(np.std(np.diff(noise,axis=1))),cost_ratio_p90_over_p10=float(np.exp(np.quantile(noise,.9)-np.quantile(noise,.1))))
    # 3. Upland texture, generated against Earth.
    h,w=H-42,W-42;report['texture']=dict(generated=texture(zf[21:-21,21:-21]),earth={})
    bank=read(E/'LP_R04_20261025/dqi12/measure_r1/out/DESCRIPTORS.json')
    for name,source in bank['sources'].items():
        fr=source['frames'][0]['frame'];hp,mp=a.root/fr['source']['path'],a.root/fr['mask']['path']
        with np.load(hp,allow_pickle=False) as f:ze=f[fr['height_key']]
        with np.load(mp,allow_pickle=False) as f:eligible=f[fr['mask_key']].astype(bool)
        means,masks,_=reference_use._comparison_support(ze,eligible,float(abs(fr['transform'][0])),source['consumer_contract'],target_spacing_m=50);full=masks['landscape_context']
        if full.shape[0]<h or full.shape[1]<w:continue
        ii=np.pad(np.cumsum(np.cumsum(full,0),1),((1,0),(1,0)));count=ii[h:,w:]-ii[:-h,w:]-ii[h:,:-w]+ii[:-h,:-w];r0,c0=np.unravel_index(int(np.argmax(count)),count.shape)
        if count[r0,c0]/(h*w)<.95:continue
        crop=means[r0:r0+h,c0:c0+w].copy();ok=full[r0:r0+h,c0:c0+w]
        if not ok.all():
            _,(iy,ix)=ndimage.distance_transform_edt(~ok,return_indices=True);crop=crop[iy,ix]
        report['texture']['earth'][name]=texture(crop)
    # Picture: height above base (grey), trunk red, large channels blue, hillslope caps yellow; and a 4x zoom of the bottom strip.
    g=np.clip(dz/60.,0,1);img=np.stack([g*255]*3,-1).astype(np.uint8);img[stages['capped']]=(230,210,60);img[big.reshape(H,W)]=(40,90,230);img[trunk]=(230,40,40)
    zoom=np.repeat(np.repeat(img[H-21-60:H-21],4,0),4,1);sheet=Image.new('RGB',(max(W,zoom.shape[1])+24,H+zoom.shape[0]+36),(250,250,246))
    sheet.paste(Image.fromarray(img),(12,12));sheet.paste(Image.fromarray(zoom),(12,H+24));sheet.save(a.out/'INSPECT.png')
    (a.out/'REPORT.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
