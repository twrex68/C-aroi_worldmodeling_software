"""Read-only: how level is the coarse surface of the real inland control frame?

Consuming step: README shortest path step 3 (one real inland comparison). The network-first route
inherits channel levels from fixed roots and so needs a near-level base. This measures the registered
controls only (lp5012 CONTROLS.npz); it constructs nothing and writes one small report.
"""
import argparse,hashlib,json,traceback
from pathlib import Path
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir()
try:
    import numpy as np
    from scipy import ndimage
    from PIL import Image,ImageDraw
    import cearoi_metric_v1 as M                                    # the world's own km per degree (probe_r15 wrongly used Earth's)
    P=a.root/'ChatGPT/world_model/evidence/LP_R04_20261025/lp5012/prepare_r1/out';profile=json.loads((P/'PROFILE.json').read_text(encoding='utf-8-sig'))
    path=a.root/profile['inputs']['terrain']['path'];assert hashlib.sha256(path.read_bytes()).hexdigest()==profile['inputs']['terrain']['sha256']
    with np.load(path,allow_pickle=False) as f:z,authored,context,ports=(f[k] for k in ('height_m','authored_fixed','context_fixed','outlets'))
    fr=profile['metric_frame'];h,w=z.shape;dy=fr['dlat_deg']*M.KM_PER_DEG;lat=fr['lat_n']-(np.arange(h)+.5)*fr['dlat_deg'];dx=fr['dlon_deg']*M.KM_PER_DEG*np.cos(np.radians(lat))
    q=lambda v,qs=(0,.05,.25,.5,.75,.95,1):{('p%02d'%round(100*x)):float(np.quantile(v,x)) for x in qs}
    zf=z.astype(float);gy,gx=np.gradient(zf);slope=np.hypot(gy/dy,gx/dx[:,None])                       # m per km
    free=~(authored|context);fixed=authored|context
    # 1 km blocks (about 20 by 20 cells) for window relief of the coarse surface at several scales.
    b=int(round(1./dy));H,W=h//b,w//b;blocks=zf[:H*b,:W*b].reshape(H,b,W,b);lo,hi,mean=blocks.min((1,3)),blocks.max((1,3)),blocks.mean((1,3))
    def window(km):return q((ndimage.maximum_filter(hi,size=km)-ndimage.minimum_filter(lo,size=km)).ravel())
    # What the constructor would see: each editable cell against the height of its nearest fixed cell (its likely root).
    dist,(iy,ix)=ndimage.distance_transform_edt(~fixed,sampling=(dy,float(dx.mean())),return_indices=True)
    against=(zf-zf[iy,ix])[free]
    ay,ax=np.nonzero(authored&~context)
    report=dict(passed=True,shape=[h,w],cells=int(z.size),cell_km=[dy,float(dx.min()),float(dx.max())],frame_km=[h*dy,float(w*dx.mean())],
        fixed_cells=int(fixed.sum()),authored_interior_cells=int(len(ay)),authored_interior=[dict(row=int(r),col=int(c),height_m=float(z[r,c])) for r,c in zip(ay[:20],ax[:20])],
        ports=int(ports.sum()),ports_on_edges=dict(north=int(ports[0].sum()),south=int(ports[-1].sum()),west=int(ports[:,0].sum()),east=int(ports[:,-1].sum())),
        base_height_m=q(zf.ravel()),base_range_m=float(zf.max()-zf.min()),port_height_m=q(zf[ports]),context_height_m=q(zf[context]),
        base_slope_m_per_km=q(slope[free]),base_window_relief_m={'%d_km'%k:window(k) for k in (1,5,20,50)},
        distance_to_nearest_fixed_km=q(dist[free]),height_minus_nearest_fixed_m=q(against),
        share_within_m_of_nearest_fixed={str(t):float((abs(against)<=t).mean()) for t in (1,2,5,10,20,30,60)},
        height_minus_lowest_port_m=q((zf-zf[ports].min())[free]),unique_base_values=int(np.unique(z).size),
        constructor_limits_on_fixture=dict(design_relief_m=30.131328581968866,raise_limit_m=60.26265716393773,channel_rise_max_m=7.532832145492216),
        note='Diagnostic of registered controls. No terrain constructed.')
    # Diagnostic picture of the registered coarse surface only: tint by height, light shading, fixed cells and ports marked.
    k=4;small=zf[::k,::k];sy,sx=np.gradient(small*30.,dy*k*1000.,float(dx.mean())*k*1000.)
    shade=np.clip(.7+.5*(sx-sy)/np.sqrt(1+sx*sx+sy*sy),.25,1.15)[...,None]
    v=np.clip((small-290.)/40.,0,1)[...,None];lo_c,mid_c,hi_c=np.array([70,120,80.]),np.array([215,200,140.]),np.array([150,95,60.])
    rgb=np.where(v<.5,lo_c+(mid_c-lo_c)*(v/.5),mid_c+(hi_c-mid_c)*((v-.5)/.5))
    rgb=np.where((small<290)[...,None],np.array([60,90,150.]),rgb);rgb=np.where((small>330)[...,None],np.array([110,70,60.])+60*np.clip((small-330)/270,0,1)[...,None],rgb)
    img=np.clip(rgb*shade,0,255).astype(np.uint8);img[ports[::k,::k]]=(255,0,200);img[max(0,ay[0]//k-3):ay[0]//k+4,max(0,ax[0]//k-3):ax[0]//k+4]=(255,255,0)
    sheet=Image.new('RGB',(img.shape[1]+24,img.shape[0]+96),(250,250,246));sheet.paste(Image.fromarray(img),(12,12));d=ImageDraw.Draw(sheet);y0=img.shape[0]+20
    bar=int(round(20./(float(dx.mean())*k)));d.line((12,y0,12+bar,y0),fill=(0,0,0),width=3)
    for i,t in enumerate(('20 km. North up. Registered COARSE control heights of the inland 50 m frame (no generated terrain).','Green to tan to brown: 290 to 330 m. Blue: below 290 m. Dark brown: above 330 m (to 598 m). Shading exaggerated 30x.','Magenta edge cells: registered outlets. Yellow square: the authored anchor (308.086 m). Diagnostic, not a review layout.')):d.text((12,y0+8+16*i),t,fill=(20,20,20))
    sheet.save(a.out/'COARSE_BASE.png')
    report.update(metric='cearoi_metric_v1.KM_PER_DEG=%r'%M.KM_PER_DEG,share_above_330_m=float((zf>330).mean()),share_below_290_m=float((zf<290).mean()),share_290_to_330_m=float(((zf>=290)&(zf<=330)).mean()),
        slope_percent_share_over={str(t):float((slope[free]/10.>t).mean()) for t in (.05,.1,.5,1,2)})
    (a.out/'REPORT.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
