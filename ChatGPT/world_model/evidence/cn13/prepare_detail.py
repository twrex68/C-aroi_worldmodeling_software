"""Parameterize the closed cf13 image reader without changing its algorithm."""
from pathlib import Path
import json
D=Path(__file__).resolve().parent;R=D.parents[3]
cfg=dict(fan_ids=[20493],fan_table='ChatGPT/world_model/evidence/cf13/compare_r3/out/FAN_TARGETS.json',source_report='ChatGPT/world_model/evidence/cf13/compare_r3/out/REPORT.json',image_catalog='ChatGPT/world_model/evidence/ci13/imagery_r1/out/REPORT.json',margin_cells=8,max_pixels=3000000,max_tiles=15)
(D/'DETAIL_PLAN.json').write_text(json.dumps(cfg,indent=2)+'\n',encoding='utf-8')
s=(R/'ChatGPT/world_model/evidence/cf13/focused_imagery.py').read_text(encoding='utf-8-sig')
changes={
 'the two adjacent largest retained fan targets; no styled layout or new DEM.':'configured retained fan targets. The closed cf13 reader is immutable; this\n+successor parameterizes its inputs. No styled layout or new DEM.'.replace('\n+','\n'),
 "('root','work','out')":"('root','work','out','manifest')",
 "R=a.root;D=R/'ChatGPT/world_model/evidence/cf13'":"R=a.root",
 "fans=[x for x in read(D/'compare_r2/out/FAN_TARGETS.json') if x['objectid'] in (21391,21376)]":"cfg=read(a.manifest);sr=read(R/cfg['source_report']);grid=Affine(*sr['transform'])\nfans=[x for x in read(R/cfg['fan_table']) if x['objectid'] in cfg['fan_ids']]",
 'assert len(fans)==2':"assert len(fans)==len(cfg['fan_ids']);margin=cfg['margin_cells']",
 'for b in boxes)-8':'for b in boxes)-margin','for b in boxes)+8':'for b in boxes)+margin',
 'Transformer.from_crs(32759,2193':"Transformer.from_crs(sr['crs'],2193",
 'tx.transform(526500+50*x,5203900-50*y)':'tx.transform(*(grid*(x,y)))',
 'assert w*h<3000000':"assert w*h<cfg['max_pixels']",
 "prior_path=R/'ChatGPT/world_model/evidence/ci13/imagery_r1/out/REPORT.json'":"prior_path=R/cfg['image_catalog']",
 'assert 0<len(requests)<=15':"assert 0<len(requests)<=cfg['max_tiles']",
 'report=dict(qualified=False':"report=dict(manifest_sha256=sha(a.manifest),fan_table_sha256=sha(R/cfg['fan_table']),source_report_sha256=sha(R/cfg['source_report']),qualified=False"}
for old,new in changes.items():assert old in s; s=s.replace(old,new)
compile(s,str(D/'focused_imagery_r2.py'),'exec')
(D/'focused_imagery_r2.py').write_text(s,encoding='utf-8')
