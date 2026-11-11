"""Retain the four official 5 m island archives, using the verified transport."""
from pathlib import Path
import json,xml.etree.ElementTree as ET,hashlib,time,traceback,subprocess,shutil
from c1_etopo_windows_v10 import verified_windows_response
ROOT=Path(__file__).resolve().parents[4];B=ROOT/'ChatGPT/world_model/evidence/LP_R04_20261025'
OUT=B/'district_france_download_20261110/out';OUT.mkdir();WORK=OUT.with_name('work');WORK.mkdir()
ns={'a':'http://www.w3.org/2005/Atom','g':'https://data.geopf.fr/annexes/ressources/xsd/gpf_dl.xsd'};results=[]
for dept in ['D976','D974','D971','D972']:
    result=dict(department=dept)
    try:
        p=B/f'district_france_packages_20261110/out/{dept}/{dept}_https/response.bin';root=ET.fromstring(p.read_bytes());entries=root.findall('a:entry',ns);assert len(entries)==1
        entry=entries[0];link=entry.find('a:link',ns);url=link.attrib['href'];size=int(link.attrib['{'+ns['g']+'}length']);assert size<=700*2**20
        with verified_windows_response(url,size+1,OUT/dept):pass
        dest=OUT/dept/'response.bin';assert dest.stat().st_size==size
        with dest.open('rb') as f:digest=hashlib.file_digest(f,'sha256').hexdigest()
        with dest.open('rb') as f:md5=hashlib.file_digest(f,'md5').hexdigest()
        listing=subprocess.run([shutil.which('tar.exe'),'-tf',str(dest)],capture_output=True,timeout=60)
        (OUT/(dept+'.listing.txt')).write_bytes(listing.stdout);(WORK/(dept+'.listing.stderr.txt')).write_bytes(listing.stderr);assert listing.returncode==0
        result.update(status='NATIVE_ARCHIVE_RETAINED',archive=str(dest.relative_to(ROOT)),sha256=digest,bytes=size,published_content_token=entry.findtext('a:content',namespaces=ns),computed_md5=md5,url=url,members=len(listing.stdout.splitlines()))
    except Exception as exc:result.update(status='FAILED',failure=str(exc));(WORK/(dept+'_failure.txt')).write_text(traceback.format_exc(),encoding='utf-8')
    (OUT/(dept+'.READBACK.json')).write_text(json.dumps(result,indent=2),encoding='utf-8');results.append(result)
(OUT/'REPORT.json').write_text(json.dumps(dict(results=results,layouts=0,terrain_attempts=0),indent=2),encoding='utf-8')
