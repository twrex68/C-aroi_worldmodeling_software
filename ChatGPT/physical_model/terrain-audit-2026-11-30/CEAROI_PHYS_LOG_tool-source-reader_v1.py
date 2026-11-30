"""Reuse the source-only audit extractor for current nested tools."""
import importlib.util
import json
from pathlib import Path
import re
from world_model.evidence.wa33.common import dispatch
from world_model.safe_io import file_identity

def main(a):
    helper=Path(__file__).with_name('CEAROI_PHYS_LOG_feature-source-reader_v1.py')
    spec=importlib.util.spec_from_file_location('audit_source_extractor',helper)
    reader=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(reader)
    groups={}
    for path in (a.root/'ChatGPT/world_model/tools').glob('*.py'):
        family=re.sub(r'_v\d+$','',path.stem)
        groups[family]='ChatGPT/world_model/tools/'+family+('_v*.py' if re.search(r'_v\d+$',path.stem) else '.py')
    reader.GROUPS=groups
    reader.main(a)
    roster=a.out/'CEAROI_PHYS_LOG_feature-source-roster_v1.json'
    record=json.loads(roster.read_text(encoding='utf-8'))
    record['audit_extractor']=dict(path=str(helper),**file_identity(helper))
    roster.write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8')

if __name__=='__main__':dispatch(main)
