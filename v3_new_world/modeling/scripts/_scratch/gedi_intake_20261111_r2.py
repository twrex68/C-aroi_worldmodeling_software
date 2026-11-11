"""Stream the expanded author-requested GEDI subset without copying raw files.
REUSE: gedi_intake_20261111 field checks, exact IDs, hashes and missingness.
Only selected observations and small geographic diagnostics are retained.
"""
from pathlib import Path
import sys,json,hashlib,re,datetime,collections
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025';O=B/'gedi_expansion_intake_20261111/out';O.with_name('work').mkdir();sys.stderr=(O.with_name('work')/'failure.log').open('x',buffering=1);O.mkdir()
import h5py
import numpy as np
src=Path('C:/Users/Zakalwe/Downloads/GEDI02_A_003-20261111_234822');files=sorted(src.glob('*_V003_subsetted.h5'));before={p.name:(p.stat().st_size,p.stat().st_mtime_ns) for p in files};assert len(files)==209 and sum(x[0] for x in before.values())==980075799
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
prior=B/'gedi_intake_r4_20261111/out';pr=read(prior/'REPORT.json');assert sha(prior/'shots.npz')==pr['extracted_sha256']
with np.load(prior/'shots.npz') as f:oldids=f['shot_number']
fields='beam degrade_flag delta_time elev_highestreturn elev_lowestmode elevation_bias_flag l2a_quality_flag_rel3 lat_lowestmode lon_lowestmode num_detectedmodes selected_algorithm selected_mode sensitivity shot_number solar_elevation surface_flag geophys_corr/geoid geophys_corr/geoid_free2mean'.split()
cols={k.replace('/','__'):[] for k in fields};cols.update(rh98=[],orbit=[],granule_index=[],selected_mode_present=[]);ids=[];counts=collections.Counter();bins=collections.Counter();allbounds=[180.,90.,-180.,-90.];selectedbounds=allbounds.copy();records=[];missing=[];versions=collections.Counter()
start=(datetime.datetime(2021,1,1)-datetime.datetime(2018,1,1)).total_seconds();end=(datetime.datetime(2022,1,1)-datetime.datetime(2018,1,1)).total_seconds()
cuts=np.array([-np.inf,0,50,250,1000,2000,3000,4000,np.inf]);elevcounts=np.zeros(len(cuts)-1,dtype=np.int64);spatial=collections.Counter();grounds=[]
def plain(x):return x.decode('utf-8') if isinstance(x,bytes) else str(x)
for fi,p in enumerate(files):
 row=dict(name=p.name,bytes=before[p.name][0],mtime_ns=before[p.name][1],sha256=sha(p),beams=[],shots=0);records.append(row)
 with h5py.File(p,'r') as f:
  assert plain(f.attrs['short_name'])=='GEDI_L2A';identity=f['METADATA/DatasetIdentification'].attrs;assert plain(identity['fileName']).endswith('_V003.h5');versions[plain(identity['VersionID'])]+=1;orbit=int(re.search(r'_O(\d+)_',p.name).group(1))
  for bn in sorted(k for k in f if k.startswith('BEAM')):
   b=f[bn];absent=[k for k in fields+['rh'] if k not in b];assert all(k=='selected_mode' for k in absent),(p.name,bn,absent)
   n=len(b['shot_number']);a={k:b[k][:] if k in b else np.full(n,255,np.uint8) for k in fields};assert b['rh'].shape==(n,101);rh98=b['rh'][:,98]
   assert all(v.shape==(n,) for v in a.values()) and a['shot_number'].dtype==np.uint64;ids.append(a['shot_number']);row['shots']+=n;counts['shots']+=n;counts['beam_groups']+=1
   if absent:missing.append(dict(file=p.name,beam=bn,fields=absent,shots=n))
   lat=a['lat_lowestmode'];lon=a['lon_lowestmode'];dt=a['delta_time'];finite=np.isfinite(lat)&np.isfinite(lon)&np.isfinite(dt);assert finite.all()
   inside=(lon>=132.70737)&(lon<=138.29269)&(lat>=-4.89435)&(lat<=-1.30571);counts['outside_requested_bbox']+=int((~inside).sum());counts['outside_2021']+=int(((dt<start)|(dt>=end)).sum())
   allbounds=[min(allbounds[0],float(lon.min())),min(allbounds[1],float(lat.min())),max(allbounds[2],float(lon.max())),max(allbounds[3],float(lat.max()))]
   h=a['elev_lowestmode'].astype(float);g=a['geophys_corr/geoid'].astype(float);ground=h-g;physical=np.isfinite(ground)&(h>-1000)&(h<25000)&(g>=-107)&(g<=86)&(a['sensitivity']>0)&(a['sensitivity']<1)
   keep=inside&(dt>=start)&(dt<end)&physical;counts['physical_in_bounds_and_year']+=int(keep.sum())
   for name,mask in [('release3_quality',a['l2a_quality_flag_rel3']==1),('not_degraded',a['degrade_flag']==0),('no_elevation_bias_flag',a['elevation_bias_flag']==0),('surface_with_modes',(a['surface_flag']==1)&(a['num_detectedmodes']>0)),('power_beams',np.full(n,'power' in plain(b.attrs['description']).lower())),('night',a['solar_elevation']<0),('sensitivity_gt098',a['sensitivity']>.98)]:keep &= mask;counts[name]+=int(keep.sum())
   row['beams'].append(dict(beam=bn,shots=n,screened_shots=int(keep.sum()),missing=absent))
   for k,v in a.items():cols[k.replace('/','__')].append(v[keep])
   cols['rh98'].append(rh98[keep]);cols['orbit'].append(np.full(int(keep.sum()),orbit,np.uint32));cols['granule_index'].append(np.full(int(keep.sum()),fi,np.uint16));cols['selected_mode_present'].append(np.full(int(keep.sum()),not absent,bool));grounds.append(ground[keep])
   elevcounts+=np.histogram(ground[keep],bins=cuts)[0]
   spatial.update(zip(np.floor(lon[keep]*2).astype(int).tolist(),np.floor(lat[keep]*2).astype(int).tolist()))
 assert (p.stat().st_size,p.stat().st_mtime_ns)==before[p.name],'Source changed during read'
assert sorted(p.name for p in src.glob('*_V003_subsetted.h5'))==list(before),'File set changed during read'
allids=np.concatenate(ids);unique=np.unique(allids);assert len(unique)==len(allids),'Duplicate shot IDs';overlap=np.intersect1d(unique,oldids,assume_unique=True)
d={k:np.concatenate(v) for k,v in cols.items()};ground=np.concatenate(grounds);d['ground_egm2008_tidefree']=ground
np.savez_compressed(O/'screened_shots.npz',**d)
original_frame=(d['lon_lowestmode']>=137.707374)&(d['lon_lowestmode']<=138.292697)&(d['lat_lowestmode']>=-2.894350)&(d['lat_lowestmode']<=-2.305710)
labels=['below_0','0_to_50','50_to_250','250_to_1000','1000_to_2000','2000_to_3000','3000_to_4000','4000_plus']
report=dict(status='VERIFIED_OBSERVATIONS_LANDCOVER_AND_TERRAIN_CLASSES_UNASSIGNED',requested_bbox=[132.70737,-4.89435,138.29269,-1.30571],actual_bbox=allbounds,source_folder=str(src),source_bytes=sum(x[0] for x in before.values()),files=records,counts=dict(counts),unique_shots=len(unique),orbits=len(files),prior_unique_shots=len(oldids),prior_shots_present=len(overlap),prior_shots_absent=len(oldids)-len(overlap),new_shots_relative_to_prior=len(unique)-len(overlap),optional_missing=missing,metadata_internal_version_ids=dict(versions),collection_release_basis='V003 source filenames, GEDI_L2A identity, release-3 quality datasets',screened_shots=len(ground),screened_orbits=len(np.unique(d['orbit'])),screened_original_geographic_frame=int(original_frame.sum()),screened_outside_original_frame=int((~original_frame).sum()),screened_elevation_band_counts=dict(zip(labels,map(int,elevcounts))),screened_elevation_range_m=[float(ground.min()),float(ground.max())],half_degree_cells=[dict(west=x/2,south=y/2,shots=n) for (x,y),n in sorted(spatial.items())],extracted_sha256=sha(O/'screened_shots.npz'),prior_report_sha256=sha(prior/'REPORT.json'),copied_raw_files=0,limits=['No new DEMNAS coverage or terrain admission','Screened observations may include water; source/landcover checks pending','Elevation bands do not define terrain districts','Existing holdout assignments unchanged','Missing extra V3 geolocation/outlier fields','Exact DEMNAS tide convention unresolved'])
(O/'REPORT.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
assert not counts['outside_requested_bbox'] and not counts['outside_2021']
