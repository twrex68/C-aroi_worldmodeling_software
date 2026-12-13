"""Restore exact failed derived audit bytes under parent preservation instruction."""
import gzip
import hashlib
import json
from pathlib import Path
from world_model.obligations import declared
from world_model.evidence.wa33.common import dispatch

def main(a):
    assert declared.record()['declaration']['no_world_region']
    p=Path('F:/LP-terrain/ChatGPT/world_model/evidence/au121/code_r68/out/CEAROI_PHYS_LOG_failed-metadata-output-compression_v1.json')
    j=json.loads(p.read_text(encoding='utf-8'))
    dest=Path(j['original_path']);assert not dest.exists()
    h=hashlib.sha256();size=0
    with gzip.open(j['compressed_path'],'rb') as src,dest.open('xb') as out:
        while block:=src.read(1048576):out.write(block);h.update(block);size+=len(block)
    assert h.hexdigest()==j['original_sha256'] and size==j['original_bytes']
    (a.out/'CEAROI_PHYS_LOG_failed-metadata-output-restored_v1.json').write_text(json.dumps(dict(path=str(dest),bytes=size,sha256=h.hexdigest(),restored_exact=True,compressed_copy_retained=True,failed_receipt_unchanged=True,source_and_payload_mutations=0),indent=2)+'\n',encoding='utf-8')

if __name__=='__main__':dispatch(main)
