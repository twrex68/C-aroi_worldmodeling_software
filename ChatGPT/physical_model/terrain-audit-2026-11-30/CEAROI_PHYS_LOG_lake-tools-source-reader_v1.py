"""Expose historical Carrand/Saral tools without importing their producers."""
import importlib.util
import csv
import json
from pathlib import Path
import re
from world_model.evidence.wa33.common import dispatch
from world_model.safe_io import file_identity

def main(a):
    helper=Path(__file__).with_name('CEAROI_PHYS_LOG_feature-source-reader_v1.py')
    spec=importlib.util.spec_from_file_location('audit_source_extractor',helper)
    reader=importlib.util.module_from_spec(spec);spec.loader.exec_module(reader)
    groups={}
    pending=Path(__file__).with_name('CEAROI_PHYS_LOG_remaining-hint-coverage_v1.csv')
    with pending.open(encoding='utf-8-sig',newline='') as stream:
        for row in csv.DictReader(stream):
            path=Path(row['path'])
            if path.suffix!='.py' or not any(name in path.name for name in ('carrand','saral')):continue
            if not re.match(r'(build_|fit_|calibrate_|saral_continuous_terrain|saral_valley_(grade_limiter|grade_reader|grading)|carrand_(saral_terrain_reader|falls_terrain_reader|fjord_sparse|driver_water_priority))',path.stem):continue
            family=re.sub(r'_v\d+$','',path.stem)
            groups[family]=path.parent.relative_to(a.root).as_posix()+'/'+family+('_v*.py' if re.search(r'_v\d+$',path.stem) else '.py')
    groups['c1_l8_carrand_locator']='v3_new_world/modeling/scripts/c1_l8_carrand_locator_v*.py'
    reader.GROUPS=groups;reader.main(a)
    roster=a.out/'CEAROI_PHYS_LOG_feature-source-roster_v1.json'
    record=json.loads(roster.read_text(encoding='utf-8'))
    record['audit_extractor']=dict(path=str(helper),**file_identity(helper))
    record['scope_index']=dict(path=str(pending),**file_identity(pending))
    record['scope']='numeric/readers selected from exact pending roster; orchestration separately assigned'
    roster.write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8')

if __name__=='__main__':dispatch(main)
