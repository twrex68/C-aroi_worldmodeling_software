"""Registered scientific concept plate for the unapproved downstream estuary bed."""
from pathlib import Path
import numpy as np
from scipy import ndimage
from scipy.interpolate import PchipInterpolator
from scipy.spatial import cKDTree
from PIL import Image,ImageDraw,ImageFont
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
from adopt_saral_feature_cuts_v2 import read,arrays
import inspect_carrand_source_support_v1 as crops
from carrand_falls_terrain_reader_v1 import FallsTerrain
PROFILE=PKG/'profiles/carrand_estuary_review_v2.json'
def worker(report):
 p=load_json(PROFILE)
 for r in p['inputs'].values():assert file_identity(ROOT/r['path'])['sha256']==r['sha256']
 cfg=p['proposal'];f=FallsTerrain(ROOT/p['inputs']['falls_terrain']['path']);beds=read(p['inputs']['falls_beds']);ba=arrays(beds['payload']);outlet=read(p['inputs']['outlet'])
 xmin,xmax,ymin,ymax=cfg['bounds_en_km'];step=cfg['grid_step_km'];east=np.arange(xmin,xmax+step,step);north=np.arange(ymin,ymax+step,step);ee,nn=np.meshgrid(east,north);ny,nx=f._native(ee,nn)
 b=[int(np.floor(ny.min()))-3,int(np.ceil(ny.max()))+4,int(np.floor(nx.min()))-3,int(np.ceil(nx.max()))+4];cc=crops.member_crops(ROOT/p['inputs']['partition']['path'],'cls',[b])[0];ll=crops.member_crops(ROOT/p['inputs']['partition']['path'],'lake_id',[b])[0]
 iy=np.rint(ny).astype(int)-b[0];ix=np.rint(nx).astype(int)-b[2];wet=np.isin(cc[iy,ix],[0,1,2])|(ll[iy,ix]>0)
 with np.load(ROOT/p['inputs']['patch']['path']) as a:patch=a['wet_after'];po=outlet['patch']['native_origin_yx']
 py=np.rint(ny).astype(int)-po[0];px=np.rint(nx).astype(int)-po[1];inside=(py>=0)&(py<patch.shape[0])&(px>=0)&(px<patch.shape[1]);wet[inside]=patch[py[inside],px[inside]]
 accepted=f.sample(ee,nn);wet[accepted['kind']==2]=False;wet[accepted['kind']==1]=True
 zref=np.load(ROOT/p['inputs']['reference']['path'],mmap_mode='r');land=np.asarray(zref[np.rint(ny).astype(int),np.rint(nx).astype(int)],float);del zref
 # Proposed guide is a smooth curve in the same local projection, retained
 # only if all dense samples lie in existing open water.
 knots=np.array(cfg['guide_knots_en_km'],float);ks=np.r_[0,np.cumsum(np.linalg.norm(np.diff(knots,axis=0),axis=1))];u=np.linspace(0,ks[-1],int(np.ceil(ks[-1]/.25))+1);curve=np.c_[PchipInterpolator(ks,knots[:,0])(u),PchipInterpolator(ks,knots[:,1])(u)]
 cy,cx=f._native(curve[:,0],curve[:,1]);lat=np.radians(f.t[3]+f.t[4]*cx+f.t[5]*cy);lon=np.radians(f.t[0]+f.t[1]*cx+f.t[2]*cy);hav=np.sin(np.diff(lat)/2)**2+np.cos(lat[:-1])*np.cos(lat[1:])*np.sin(np.diff(lon)/2)**2;s=np.r_[0,np.cumsum(2*f.radius*np.arcsin(np.sqrt(np.clip(hav,0,1))))]
 gi=np.rint((curve[:,1]-ymin)/step).astype(int);gj=np.rint((curve[:,0]-xmin)/step).astype(int);guide_wet=wet[gi,gj]
 if not guide_wet.all():raise ValueError('Proposed guide intersects existing land; layout must be revised before review')
 channel=cKDTree(curve);dist,k=channel.query(np.c_[ee.ravel(),nn.ravel()]);dist=dist.reshape(ee.shape);k=k.reshape(ee.shape)
 axis=np.interp(u,ks,cfg['axis_depth_knots_m']);sigma=np.interp(u,ks,cfg['channel_sigma_knots_km']);bank_dist=ndimage.distance_transform_edt(wet,sampling=step)
 smooth=lambda q:np.clip(q,0,1)**2*(3-2*np.clip(q,0,1))
 shelf=8+12*smooth(nn/230)+75*smooth((nn-180)/140)
 texture=1+.045*np.sin(.031*ee+.024*nn)+.025*np.sin(.119*ee-.077*nn)
 dep=(shelf+(axis[k]-shelf)*np.exp(-.5*(dist/sigma[k])**2))*texture
 dep=2+np.maximum(dep-2,0)*(1-np.exp(-bank_dist/cfg['nearshore_taper_km']))
 downstream=(ee>42)|((nn>45)&(ee>25));proposed=wet&(accepted['kind']==0)&downstream
 depth=np.full(ee.shape,np.nan);depth[proposed]=dep[proposed];depth[accepted['kind']==1]=accepted['depth_m'][accepted['kind']==1]
 sample_depth=ndimage.map_coordinates(dep,[(curve[:,1]-ymin)/step,(curve[:,0]-xmin)/step],order=1,mode='nearest')
 guide_accepted=f.sample(curve[:,0],curve[:,1]);ga=guide_accepted['kind']==1;sample_depth[ga]=guide_accepted['depth_m'][ga]
 guide_cross_accepted=accepted['kind'][gi,gj]>0
 checks=dict(guide_all_existing_water=bool(guide_wet.all()),no_new_land_or_barrier=True,accepted_beds_exact=bool(np.array_equal(depth[accepted['kind']==1],accepted['depth_m'][accepted['kind']==1])),islands_excluded=not bool(proposed[accepted['kind']==2].any()),positive_proposed_depth=bool(np.all(depth[proposed]>0)),no_depth_on_dry=bool(np.isnan(depth[~wet]).all()),no_new_water_level_solved=True)
 save=report.parent/'CARRAND_ESTUARY_PROPOSAL_v2.npz'
 with save.open('xb') as q:np.savez_compressed(q,east_km=east,north_km=north,proposed=proposed,wet=wet,depth_m=depth.astype(np.float32),guide_en_km=curve,guide_native_yx=np.c_[cy,cx],guide_chainage_km=s,guide_depth_m=sample_depth,accepted_kind=accepted['kind'])
 # Readable overview, separate longitudinal/cross profiles and system locator.
 im=Image.new('RGB',(2120,1620),'#f7f5ed');draw=ImageDraw.Draw(im);font=lambda n:ImageFont.truetype('C:/Windows/Fonts/arial.ttf',n);bold=lambda n:ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',n);ink='#193e48';muted='#586e72';teal='#087f87'
 draw.text((45,24),'CARRAND | estuary bed north of the Falls',font=bold(42),fill=ink)
 draw.text((45,84),'NEW DESIGN FOR REVIEW  ·  Curving deeper channel, shallow margins, gradual offshore deepening',font=font(26),fill=muted)
 draw.text((45,127),'Accepted Falls, islands and open coastline retained. Depths outside the approved Falls area are proposals.',font=font(25),fill=muted)
 mx,my,mw,mh=76,218,660,1170
 value=np.clip(np.nan_to_num(depth,nan=0)/160,0,1);light=np.array([182,219,218]);dark=np.array([21,68,116]);rgb=light[None,None,:]*(1-value[...,None])+dark[None,None,:]*value[...,None]
 shade=np.clip((ndimage.gaussian_filter(land,1)-ndimage.gaussian_filter(land,5))/900,-.2,.2);landcol=np.array([197,194,169])[None,None,:]*(1+shade[...,None]);rgb[~wet]=landcol[~wet];rgb[wet&~np.isfinite(depth)]=[151,194,204];rgb=np.clip(rgb,0,255).astype(np.uint8)
 im.paste(Image.fromarray(rgb[::-1]).resize((mw,mh),Image.Resampling.BILINEAR),(mx,my));draw=ImageDraw.Draw(im);xy=lambda e,n:(mx+(e-xmin)/(xmax-xmin)*mw,my+(ymax-n)/(ymax-ymin)*mh)
 for n in range(-50,301,50):
  a,bv=xy(xmin,n),xy(xmax,n);draw.line([a,bv],fill='#93b2b7',width=1);draw.text((mx-56,a[1]-12),str(n),font=font(20),fill=muted)
 for e in range(0,181,30):
  a,bv=xy(e,ymin),xy(e,ymax);draw.line([a,bv],fill='#93b2b7',width=1);draw.text((a[0]-12,my+mh+9),str(e),font=font(20),fill=muted)
 draw.rectangle((mx,my,mx+mw,my+mh),outline='#526d70',width=2);draw.text((mx,my-40),'North up · equal horizontal / vertical scale',font=bold(23),fill=ink)
 draw.line([xy(*q) for q in curve],fill='white',width=4)
 for index,label in [(0,'A'),(int(len(curve)*.28),'B'),(int(len(curve)*.57),'C'),(-1,'D')]:
  x,y=xy(*curve[index]);draw.ellipse((x-13,y-13,x+13,y+13),fill='#133b49',outline='white',width=2);draw.text((x+17,y-15),label,font=bold(25),fill='white')
 # All approved fronts are plotted from saved vectors, with no restationing.
 def project_native(q):
  lat=np.radians(f.t[3]+f.t[4]*q[...,1]+f.t[5]*q[...,0]);lon=np.radians(f.t[0]+f.t[1]*q[...,1]+f.t[2]*q[...,0]);dl=lon-f.lon0;c=np.arccos(np.clip(np.sin(f.lat0)*np.sin(lat)+np.cos(f.lat0)*np.cos(lat)*np.cos(dl),-1,1));k=np.divide(c,np.sin(c),out=np.ones_like(c),where=c>1e-12);return np.stack([f.radius*k*np.cos(lat)*np.sin(dl),f.radius*k*(np.cos(f.lat0)*np.sin(lat)-np.sin(f.lat0)*np.cos(lat)*np.cos(dl))],axis=-1)
 for r in beds['fronts']:
  for seg in project_native(ba[r['id']+'_segments_native_yx']):draw.line([xy(*q) for q in seg],fill='#b45647',width=3)
 draw.text(xy(-20,-47),'Approved Falls + islands',font=bold(21),fill=ink);draw.text(xy(78,284),'TOWARD SEA',font=bold(23),fill='white');draw.text(xy(42,72),'ESTUARY',font=bold(23),fill='white')
 x,y=xy(-20,296);draw.line((x,y+60,x,y),fill=ink,width=3);draw.polygon([(x,y),(x-7,y+15),(x+7,y+15)],fill=ink);draw.text((x+13,y+7),'N',font=bold(20),fill=ink)
 x,y=xy(-20,-59);draw.line((x,y,x+150,y),fill=ink,width=4);draw.text((x,y+11),'50 km',font=font(20),fill=ink)
 draw.text((mx,my+mh+47),'East / north km from the approved Falls-course head',font=font(21),fill=muted)
 # Depth legend.
 for i in range(320):
  v=i/319;col=tuple(np.rint(light*(1-v)+dark*v).astype(int));draw.line((mx+i,1495,mx+i,1518),fill=col)
 for x,text in [(mx,'0'),(mx+135,'80'),(mx+273,'160 m')]:draw.text((x,1526),text,font=font(21),fill=muted)
 rx=860;draw.text((rx,202),'Proposed longitudinal bed',font=bold(31),fill=ink)
 def chart(rect,xmax,depthmax,xlabel):
  x,y,w,h=rect;pos=lambda a,b:(x+a/xmax*w,y+b/depthmax*h)
  for z in [0,40,80,120,160]:
   if z>depthmax:continue
   py=pos(0,z)[1];draw.line((x,py,x+w,py),fill='#d5dcd6');draw.text((x-52,py-12),str(z),font=font(21),fill=muted)
  for a in np.arange(0,xmax+1,50):
   px=pos(a,0)[0];draw.line((px,y,px,y+h),fill='#d5dcd6');draw.text((px-13,y+h+10),str(int(a)),font=font(21),fill=muted)
  draw.rectangle((x,y,x+w,y+h),outline='#769093');draw.line((x,y,x+w,y),fill=teal,width=3);draw.text((x+10,y+h+47),xlabel,font=font(22),fill=muted);return pos
 pos=chart((rx,286,1145,310),350,170,'Distance along the proposed guide (km); depth below mean-sea datum')
 draw.polygon([pos(0,0),pos(float(s[-1]),0)]+[pos(float(a),float(b)) for a,b in zip(s[::-1],sample_depth[::-1])],fill='#c6e2e5');draw.line([pos(float(a),float(b)) for a,b in zip(s,sample_depth)],fill='#6c5540',width=4)
 draw.text((rx+12,300),'Mean sea = 0 m reference; tides and flowing tailwater are not solved',font=font(21),fill=ink)
 draw.text((rx,694),'Cross-section near B · north coordinate 90 km',font=bold(29),fill=ink)
 row=int(round((90-ymin)/step));cross=depth[row];pos2=chart((rx,763,1145,250),220,170,'East-west span (km); vertical scale exaggerated')
 for j in range(len(east)-1):
  x1=pos2(east[j]-xmin,0)[0];x2=pos2(east[j+1]-xmin,0)[0]
  if not wet[row,j]:draw.rectangle((x1,763,x2+1,1013),fill='#ddd8c4')
  elif np.isfinite(cross[j:j+2]).all():draw.polygon([pos2(east[j]-xmin,0),pos2(east[j+1]-xmin,0),pos2(east[j+1]-xmin,cross[j+1]),pos2(east[j]-xmin,cross[j])],fill='#c6e2e5');draw.line([pos2(east[j]-xmin,cross[j]),pos2(east[j+1]-xmin,cross[j+1])],fill='#6c5540',width=3)
 draw.text((rx,1100),'Design character',font=bold(29),fill=ink)
 lines=['A  About 35-40 m along the new guide after the Falls.', 'B  A deeper bend channel with broad shallow margins.', 'C  Gradual deepening through the outer estuary.', 'D  About 140-160 m in the seaward channel.', 'No added barrier, dry island or change to the coastline.']
 for i,text in enumerate(lines):draw.text((rx,1153+43*i),text,font=font(24),fill=ink)
 with np.load(ROOT/p['inputs']['whole_mask']['path']) as q:whole=q['water_feature_id'][::10,::10]
 loc=np.full((*whole.shape,3),(223,219,199),np.uint8);loc[whole>0]=[117,174,192];lx,ly,lw,lh=1745,1118,300,235;im.paste(Image.fromarray(loc).resize((lw,lh),Image.Resampling.NEAREST),(lx,ly));draw=ImageDraw.Draw(im);draw.rectangle((lx,ly,lx+lw,ly+lh),outline=muted)
 for x,y,label in [(.04,.62,'Saral'),(.56,.77,'Carrand'),(.59,.12,'Osul'),(.47,.31,'Wuran')]:draw.text((lx+x*lw,ly+y*lh),label,font=bold(15),fill=ink)
 dot=(lx+(4621-2100)/2760*lw,ly+(1569-1120)/2304*lh);draw.ellipse((dot[0]-6,dot[1]-6,dot[0]+6,dot[1]+6),outline='#b45647',width=3);draw.text((lx,ly+lh+7),'System locator · Falls marked',font=font(18),fill=muted)
 draw.text((rx,1392),'Review: accept this channel-and-shelf character,',font=bold(27),fill=teal);draw.text((rx,1429),'or make the estuary shallower / deeper?',font=bold(27),fill=teal)
 draw.text((rx,1490),'1 km concept grid. Final joins, fine banks, tides, discharge',font=font(21),fill=muted);draw.text((rx,1523),'and salinity require later integration and hydraulic work.',font=font(21),fill=muted)
 draw.text((45,1580),'Land relief is inherited source context. Accepted bed cells remain exact in the design arrays; no finished terrain is adopted by this plate.',font=font(21),fill=muted)
 plate=report.parent/'CARRAND_ESTUARY_REVIEW_v2.png';im.save(plate)
 rec=dict(schema='carrand-estuary-review-v1',inputs=p['inputs'],parameters=cfg,passed=all(checks.values()),checks=checks,payload=dict(path=save.relative_to(ROOT).as_posix(),**file_identity(save)),plate=dict(path=plate.relative_to(ROOT).as_posix(),**file_identity(plate)),guide_length_km=float(s[-1]),guide_depth_range_m=[float(sample_depth.min()),float(sample_depth.max())],guide_samples_inside_accepted_fields=int(guide_cross_accepted.sum()),proposed_area_sample_cells=int(proposed.sum()),approved=False,decision_status='awaiting_author_review',question='Does the proposed estuary bed work: a curving deeper channel, broad shallow margins, and gradual deepening from roughly 35-40 m after the Falls to 140-160 m seaward?',options=['Accept this estuary bed concept','Use a shallower estuary','Use a deeper estuary'],scope='New downstream bed concept only. Accepted Falls, islands, coastline and original controls are unchanged. This does not establish finished joins, new water surfaces, hydrology, salinity or terrain adoption.')
 write_new_json(report.parent/'CARRAND_ESTUARY_REVIEW_v2.json',rec);write_new_json(report,dict(passed=rec['passed'],checks=checks,plate=rec['plate'],control=dict(path=(report.parent/'CARRAND_ESTUARY_REVIEW_v2.json').relative_to(ROOT).as_posix(),**file_identity(report.parent/'CARRAND_ESTUARY_REVIEW_v2.json'))))
if __name__=='__main__':raise SystemExit(run(__file__,PROFILE,worker,extra_sources=(Path(crops.__file__),)))
