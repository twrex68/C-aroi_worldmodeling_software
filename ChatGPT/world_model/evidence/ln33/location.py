"""Paths and portable receipts shared between the terrain and GIS environments."""
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
EV=HERE.parent
WHOLE=[0,0,7572,8192]
POLICY=EV/'rg28/EXTERNAL_RETENTION.json'

def write(path, doc):
    path.write_text(json.dumps(doc,indent=2,allow_nan=False)+'\n',encoding='utf-8')
