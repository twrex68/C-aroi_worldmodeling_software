"""Read-only identity/header diagnosis of the stopped publication, no recovery."""
import argparse,hashlib,json,os,traceback,zipfile
from pathlib import Path
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir();D=Path(__file__).resolve().parent
try:
    import numpy as np
    journal=D/'candidate_r1/out/journal'
    blobs=list((journal/'blobs').glob('*.bin'));staging=list((journal/'staging').glob('*.npz'))
    assert len(blobs)==len(staging)==1
    blob,alias=blobs[0],staging[0]
    same=os.path.samefile(blob,alias);assert same
    with blob.open('rb') as stream:digest=hashlib.file_digest(stream,'sha256').hexdigest()
    assert blob.stem==digest
    headers={}
    with zipfile.ZipFile(blob) as archive:
        assert len(archive.infolist())==22 and all(v.compress_type==zipfile.ZIP_STORED for v in archive.infolist())
        assert archive.testzip() is None
        for item in archive.infolist():
            with archive.open(item) as stream:
                version=np.lib.format.read_magic(stream)
                assert version in ((1,0),(2,0)), version
                reader=np.lib.format.read_array_header_1_0 if version==(1,0) else np.lib.format.read_array_header_2_0
                shape,fortran,dtype=reader(stream)
            assert shape==(4179,2839) and not fortran and not dtype.hasobject
            headers[item.filename]=dict(shape=list(shape),dtype=str(dtype),bytes=int(np.prod(shape))*dtype.itemsize)
    assert sum(v['bytes'] for v in headers.values())==1186418100
    report=dict(passed=True,same_file_identity=same,blob_sha256=digest,
        filesystem_identity=dict(device=blob.stat().st_dev,file_id=blob.stat().st_ino,link_count=blob.stat().st_nlink),
        logical_alias_bytes=blob.stat().st_size+alias.stat().st_size,unique_payload_bytes=blob.stat().st_size,
        blob_relative_path=blob.relative_to(a.root).as_posix(),staging_relative_path=alias.relative_to(a.root).as_posix(),
        headers=headers,crc_readback_passed=True,commit_records=len(list(journal.glob('commit-*.json'))),
        production_report_exists=(D/'candidate_r1/out/REPORT.json').exists(),
        free_disk_bytes=__import__('shutil').disk_usage(a.root).free,
        modified_files=False,published_recovery=False,scientific_completion=False,
        cause='Two NTFS names for one payload exceed the planned logical-path output cap during commit_file hard-link publication.',
        limits=['Complete member CRC/header/hash checks do not verify finite cells, drainage, controls, descriptors or morphology.',
            'No commit or production state was published; existing checkpoint recovery must continue to ignore this orphan.'])
    (a.out/'DIAGNOSIS.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
