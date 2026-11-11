"""Fetch official archives in verified bounded HTTP byte ranges, retaining all parts."""
from pathlib import Path
import json,xml.etree.ElementTree as ET,hashlib,time,traceback,subprocess,shutil,re,os,sys
ROOT=Path(__file__).resolve().parents[4];B=ROOT/'ChatGPT/world_model/evidence/LP_R04_20261025'
cfg=json.loads(Path(sys.argv[1]).read_text(encoding='utf-8-sig'));OUT=ROOT/cfg['campaign']/'out';OUT.mkdir();WORK=OUT.with_name('work');WORK.mkdir()
ns={'a':'http://www.w3.org/2005/Atom','g':'https://data.geopf.fr/annexes/ressources/xsd/gpf_dl.xsd'};results=[];deadline=time.monotonic()+cfg['worker_seconds']
exe=shutil.which('curl.exe');assert exe and b'Schannel' in subprocess.check_output([exe,'--version'])
sizes=[]
for dept in cfg['departments']:
    xp=B/f'district_france_packages_20261110/out/{dept}/{dept}_https/response.bin';xr=ET.fromstring(xp.read_bytes());ee=[e for e in xr.findall('a:entry',ns) if e.find('a:link',ns).attrib['href'].endswith('.7z')];assert len(ee)==1;sizes.append(int(ee[0].find('a:link',ns).attrib['{'+ns['g']+'}length']))
assert 2*sum(sizes)+32*2**20<cfg['output_bytes'],'Batch must fit completely before transfer'
for dept in cfg['departments']:
    result=dict(department=dept,parts=[])
    try:
        p=B/f'district_france_packages_20261110/out/{dept}/{dept}_https/response.bin';root=ET.fromstring(p.read_bytes());entries=[e for e in root.findall('a:entry',ns) if e.find('a:link',ns).attrib['href'].endswith('.7z')];assert len(entries)==1
        entry=entries[0];link=entry.find('a:link',ns);url=link.attrib['href'];size=int(link.attrib['{'+ns['g']+'}length']);assert size<=700*2**20
        dest=OUT/(dept+'.7z');etag=None
        with dest.open('xb') as assembled:
            for offset in range(0,size,8*2**20):
                if time.monotonic()+45>deadline:raise TimeoutError('Range allocation elapsed')
                end=min(size-1,offset+8*2**20-1);length=end-offset+1;stem=f'{dept}_{offset}';part=OUT/(stem+'.bin');headers=OUT/(stem+'.headers.txt')
                command=[exe,'--silent','--show-error','--fail-with-body','--location','--proto','=https','--proto-redir','=https','--connect-timeout','10','--max-time','30','--max-filesize',str(length),'--range',f'{offset}-{end}','--dump-header',str(headers),'--output',str(part),'--write-out','%{json}']
                if etag:command+=['-H','If-Match: '+etag]
                oldpart=B/'district_france_mainland_range_20261110/out'/(stem+'.bin');oldheaders=oldpart.with_name(stem+'.headers.txt');oldstats=oldpart.with_name(stem+'.curl.json');reused=False
                if oldpart.exists() and oldpart.stat().st_size==length and oldheaders.exists() and oldstats.exists():
                    st=json.loads(oldstats.read_bytes());rr=re.findall(r'(?im)^content-range:\s*bytes (\d+)-(\d+)/(\d+)\s*$',oldheaders.read_text(encoding='latin1'))
                    if st.get('http_code')==206 and st.get('ssl_verify_result')==0 and st.get('url_effective')==url and rr and tuple(map(int,rr[-1]))==(offset,end,size):part=oldpart;headers=oldheaders;reused=True
                if not reused:
                    command+=[url];r=subprocess.run(command,capture_output=True,timeout=35);(OUT/(stem+'.curl.json')).write_bytes(r.stdout);(WORK/(stem+'.stderr.txt')).write_bytes(r.stderr);stats=json.loads(r.stdout)
                    assert r.returncode==0 and stats['http_code']==206 and stats['ssl_verify_result']==0,(stats['http_code'],stats.get('errormsg'))
                text=headers.read_text(encoding='latin1');ranges=re.findall(r'(?im)^content-range:\s*bytes (\d+)-(\d+)/(\d+)\s*$',text);assert tuple(map(int,ranges[-1]))==(offset,end,size),ranges
                tags=re.findall(r'(?im)^etag:\s*(.+?)\s*$',text)
                if tags:
                    if etag is not None:assert etag==tags[-1],'Remote archive changed'
                    etag=tags[-1]
                data=part.read_bytes();assert len(data)==length;assembled.write(data);assembled.flush();os.fsync(assembled.fileno())
                result['parts'].append(dict(offset=offset,end=end,bytes=length,path=str(part.relative_to(ROOT)),reused=reused,sha256=hashlib.sha256(data).hexdigest()))
        with dest.open('rb') as f:digest=hashlib.file_digest(f,'sha256').hexdigest()
        with dest.open('rb') as f:md5=hashlib.file_digest(f,'md5').hexdigest()
        token=entry.findtext('a:content',namespaces=ns);assert md5==token,(md5,token)
        listing=subprocess.run([shutil.which('tar.exe'),'-tf',str(dest)],capture_output=True,timeout=90);(OUT/(dept+'.listing.txt')).write_bytes(listing.stdout);(WORK/(dept+'.listing.stderr.txt')).write_bytes(listing.stderr);assert listing.returncode==0
        result.update(status='NATIVE_ARCHIVE_RETAINED',archive=str(dest.relative_to(ROOT)),sha256=digest,bytes=size,published_md5=token,computed_md5=md5,url=url,etag=etag,members=len(listing.stdout.splitlines()))
    except Exception as exc:result.update(status='FAILED_OR_PARTIAL',failure=str(exc));(WORK/(dept+'_failure.txt')).write_text(traceback.format_exc(),encoding='utf-8')
    (OUT/(dept+'.READBACK.json')).write_text(json.dumps(result,indent=2),encoding='utf-8');results.append(result)
(OUT/'REPORT.json').write_text(json.dumps(dict(results=results,layouts=0,terrain_attempts=0),indent=2),encoding='utf-8')
