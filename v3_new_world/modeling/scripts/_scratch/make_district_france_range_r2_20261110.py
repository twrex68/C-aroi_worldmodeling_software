"""Version the range reader with complete-batch size preflight and safe reuse.
The first mainland job stopped at its 4 GiB output limit. Subsequent groups
are sized before launch; retained complete range parts can be reused by digest.
"""
from pathlib import Path
import hashlib
p=Path(__file__).parent;s=(p/'district_france_range_20261110.py').read_text(encoding='utf-8')
s=s.replace('shutil,re,os','shutil,re,os,sys')
s=s.replace("OUT=B/'district_france_range_20261110/out';OUT.mkdir();WORK=OUT.with_name('work');WORK.mkdir()","cfg=json.loads(Path(sys.argv[1]).read_text(encoding='utf-8-sig'));OUT=ROOT/cfg['campaign']/'out';OUT.mkdir();WORK=OUT.with_name('work');WORK.mkdir()")
s=s.replace('time.monotonic()+1400',"time.monotonic()+cfg['worker_seconds']")
s=s.replace("for dept in ['D976','D974']:","""sizes=[]
for dept in cfg['departments']:
    xp=B/f'district_france_packages_20261110/out/{dept}/{dept}_https/response.bin';xr=ET.fromstring(xp.read_bytes());ee=[e for e in xr.findall('a:entry',ns) if e.find('a:link',ns).attrib['href'].endswith('.7z')];assert len(ee)==1;sizes.append(int(ee[0].find('a:link',ns).attrib['{'+ns['g']+'}length']))
assert 2*sum(sizes)+32*2**20<cfg['output_bytes'],'Batch must fit completely before transfer'
for dept in cfg['departments']:""")
old="""                command+=[url];r=subprocess.run(command,capture_output=True,timeout=35);(OUT/(stem+'.curl.json')).write_bytes(r.stdout);(WORK/(stem+'.stderr.txt')).write_bytes(r.stderr);stats=json.loads(r.stdout)
                assert r.returncode==0 and stats['http_code']==206 and stats['ssl_verify_result']==0,(stats['http_code'],stats.get('errormsg'))
                text=headers.read_text(encoding='latin1');ranges=re.findall(r'(?im)^content-range:\\s*bytes (\\d+)-(\\d+)/(\\d+)\\s*$',text);assert tuple(map(int,ranges[-1]))==(offset,end,size),ranges"""
new="""                oldpart=B/'district_france_mainland_range_20261110/out'/(stem+'.bin');oldheaders=oldpart.with_name(stem+'.headers.txt');oldstats=oldpart.with_name(stem+'.curl.json');reused=False
                if oldpart.exists() and oldpart.stat().st_size==length and oldheaders.exists() and oldstats.exists():
                    st=json.loads(oldstats.read_bytes());rr=re.findall(r'(?im)^content-range:\\s*bytes (\\d+)-(\\d+)/(\\d+)\\s*$',oldheaders.read_text(encoding='latin1'))
                    if st.get('http_code')==206 and st.get('ssl_verify_result')==0 and st.get('url_effective')==url and rr and tuple(map(int,rr[-1]))==(offset,end,size):part=oldpart;headers=oldheaders;reused=True
                if not reused:
                    command+=[url];r=subprocess.run(command,capture_output=True,timeout=35);(OUT/(stem+'.curl.json')).write_bytes(r.stdout);(WORK/(stem+'.stderr.txt')).write_bytes(r.stderr);stats=json.loads(r.stdout)
                    assert r.returncode==0 and stats['http_code']==206 and stats['ssl_verify_result']==0,(stats['http_code'],stats.get('errormsg'))
                text=headers.read_text(encoding='latin1');ranges=re.findall(r'(?im)^content-range:\\s*bytes (\\d+)-(\\d+)/(\\d+)\\s*$',text);assert tuple(map(int,ranges[-1]))==(offset,end,size),ranges"""
assert old in s;s=s.replace(old,new)
s=s.replace('dict(offset=offset,end=end,bytes=length,sha256=',"dict(offset=offset,end=end,bytes=length,path=str(part.relative_to(ROOT)),reused=reused,sha256=")
d=p/'district_france_range_20261110_r2.py'
with d.open('x',encoding='utf-8') as f:f.write(s)
print(hashlib.sha256(d.read_bytes()).hexdigest())
