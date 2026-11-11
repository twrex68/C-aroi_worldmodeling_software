"""Parameterize the retained ZIP range recipe without changing range validation.
REUSE: district_lungau_range_20261110, extended by configuration only.
The same French native-archive range recipe uses ZIP CRC instead of an
unavailable publisher digest. Preserve all ranges, headers and original bytes.
"""
from pathlib import Path
import json,hashlib,re,subprocess,shutil,time,zipfile,traceback,os,sys
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
cfg=json.loads(Path(sys.argv[1]).read_text(encoding='utf-8-sig'))
O=R/cfg['campaign']/'out';O.mkdir();W=O.with_name('work');W.mkdir()
url=cfg['url'];size=cfg['size'];assert url.startswith('https://') and 0<size<700*2**20
assert 2*size+32*2**20<cfg['output_bytes'],'Complete retained archive and parts must fit'
exe=shutil.which('curl.exe');assert b'Schannel' in subprocess.check_output([exe,'--version']);deadline=time.monotonic()+cfg['worker_seconds'];record=dict(url=url,size=size,parts=[],published_digest_available=False);dest=O/'native.zip';etag=cfg.get('etag')
try:
    with dest.open('xb') as f:
        for offset in range(0,size,cfg.get('chunk_bytes',8*2**20)):
            assert time.monotonic()+40<deadline,'Range deadline';end=min(size-1,offset+cfg.get('chunk_bytes',8*2**20)-1);length=end-offset+1;p=O/f'{offset}.bin';headers=O/f'{offset}.headers.txt'
            cmd=[exe,'--silent','--show-error','--fail-with-body','--location','--proto','=https','--proto-redir','=https','--connect-timeout','10','--max-time','30','--max-filesize',str(length),'--range',f'{offset}-{end}','--dump-header',str(headers),'--output',str(p),'--write-out','%{json}']
            if etag:cmd+=['-H','If-Match: '+etag]
            cmd+=[url];r=subprocess.run(cmd,capture_output=True,timeout=35);(O/f'{offset}.curl.json').write_bytes(r.stdout);(W/f'{offset}.stderr.txt').write_bytes(r.stderr);j=json.loads(r.stdout);assert r.returncode==0 and j['http_code']==206 and j['ssl_verify_result']==0,j.get('errormsg')
            text=headers.read_text(encoding='latin1');ranges=re.findall(r'(?im)^content-range:\s*bytes (\d+)-(\d+)/(\d+)\s*$',text);assert tuple(map(int,ranges[-1]))==(offset,end,size)
            tags=re.findall(r'(?im)^etag:\s*(.+?)\s*$',text)
            if tags:
                if etag:assert etag==tags[-1]
                etag=tags[-1]
            data=p.read_bytes();assert len(data)==length;f.write(data);f.flush();os.fsync(f.fileno());record['parts'].append(dict(offset=offset,end=end,bytes=length,sha256=hashlib.sha256(data).hexdigest(),path=str(p.relative_to(R))))
    with zipfile.ZipFile(dest) as z:assert z.testzip() is None;record['members']=[dict(name=i.filename,bytes=i.file_size) for i in z.infolist()]
    with dest.open('rb') as f:digest=hashlib.file_digest(f,'sha256').hexdigest()
    record.update(status='NATIVE_ARCHIVE_RETAINED',archive=str(dest.relative_to(R)),sha256=digest,etag=etag,zip_crc_passed=True)
except Exception as e:record.update(status='FAILED_OR_PARTIAL',failure=repr(e));(W/'failure.txt').write_text(traceback.format_exc(),encoding='utf-8')
(O/'REPORT.json').write_text(json.dumps(record,indent=2),encoding='utf-8')
