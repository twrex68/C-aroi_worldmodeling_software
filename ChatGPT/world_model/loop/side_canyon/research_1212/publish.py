from pathlib import Path
from markdown_it import MarkdownIt
import base64,re,zipfile,hashlib,html,os
p=Path(__file__).resolve().parent.parent
lab=p/'research_1212'
root=p.parents[2]
files=['TERRAIN-ADOPTION-REPORT.md','PROJECT-HISTORY.md','CANYON-LITERATURE.md','INDIE-CODE.md','research_1212/README.md','METHODS.md','PLANET-EVIDENCE.md','STUDIO-EVIDENCE.md','CANYON-RESET.md','FLOW-STUDY.md']
chapters=[p/x for x in files]
md=MarkdownIt('commonmark',{'html':False}).enable('table')
included=set(chapters)
body=[]
nav=[]
for ix,f in enumerate(chapters):
    s=f.read_text('utf-8-sig')
    title=s.splitlines()[0].lstrip('# ')
    nav.append(f'<a href="#c{ix}">{html.escape(title)}</a>')
    def replace(m):
        url=m.group(1)
        if url.startswith(('http','#')):return m[0]
        rel,_,anchor=url.partition('#')
        file=(f.parent/rel).resolve()
        assert file.is_file() and file.is_relative_to(root),file
        included.add(file)
        if file in chapters: return '](#c'+str(chapters.index(file))+')'
        return ']('+Path(os.path.relpath(file,p)).as_posix()+('#'+anchor if anchor else '')+')'
    s=re.sub(r'\]\(([^)]+)\)',replace,s)
    rendered=md.render(s)
    def embed(m):
        file=p/m[1]
        return 'src="data:image/png;base64,'+base64.b64encode(file.read_bytes()).decode()+'"'
    rendered=re.sub(r'src="([^"]+.png)"',embed,rendered)
    body.append(f'<article id="c{ix}"><small>CËAROI &nbsp; / &nbsp; {"RESEARCH REPORT" if ix==0 else "APPENDIX "+str(ix)}</small>'+rendered+'<a href="#index">Back to contents ↑</a></article>')
h=p/'Terrain-Research.html'
h.write_text('''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Cëaroi · Terrain research and adoption</title>
<style>
*{box-sizing:border-box}body{color:#1a3136;background:#faf9f4;margin:0;font:18px/1.62 Georgia,serif}main,header{max-width:1000px;margin:auto;padding:3vw 5vw}header{border-top:7px solid #a94420;background:#eeeae1}nav{display:grid;gap:.3em;font:16px/1.45 system-ui}summary{cursor:pointer;font:bold 18px/2 system-ui}h1,h2,h3,small{font-family:system-ui;line-height:1.2;letter-spacing:-.025em}h1{font-size:clamp(32px,5vw,54px);margin:.4em 0}h2{margin-top:2em;font-size:1.7em}h3{margin-top:1.7em}small{color:#9c3d20;font-weight:bold;letter-spacing:.12em}a{color:#076269;text-underline-offset:3px;overflow-wrap:anywhere}article{border-bottom:1px solid #b4b4a3;padding:1em 0 4em;margin-bottom:3em}img{width:100%;height:auto;cursor:zoom-in}img:focus{outline:3px solid teal}table{display:block;overflow:auto;border-collapse:collapse;font:15px/1.45 system-ui}th,td{padding:10px;text-align:left;vertical-align:top;border-bottom:1px solid #bcc6bf}th{background:#173b40;color:white}tr:nth-child(even){background:#eeede5}pre{overflow:auto;background:#eeede5;padding:15px}dialog{max-width:99vw;max-height:98vh;padding:8px}dialog img{width:auto;cursor:zoom-out}dialog::backdrop{background:#041618ce}button{font:16px system-ui} @media print{article{break-before:page}table{display:table;font-size:10pt}body{font-size:11pt}h2,h3{break-after:avoid}tr{break-inside:avoid}header{display:none}}
</style><header id="index"><details><summary>Report and nine appendices</summary><nav>'''+''.join(nav)+'''</nav></details></header><main>'''+''.join(body)+'''</main>
<dialog><button>Close</button><br><img alt="Expanded plate"></dialog><script>
const d=document.querySelector('dialog');for(const i of document.querySelectorAll('article img')){i.tabIndex=0;i.onclick=()=>{d.querySelector('img').src=i.src;d.showModal()};i.onkeydown=e=>{if(e.key==='Enter')i.click()}}d.onclick=()=>d.close()
</script></html>''',encoding='utf8')
included.add(h)
included.update(lab.glob('*.py'))
included.update(lab.glob('*.json'))
included.update((lab/'expected').glob('*.json'))
included.update([p/'feeder-dem.npz',p/'feeder_check.py',p/'reach-check.json'])
for f in ['first','second-mouth','second-hollow','second-narrow','second-reach','second-taper','second-offset','second-flow']:included.add(p/(f+'.npz'))
archive=p/'Terrain-Research-Audit.zip'
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
    hashes=[]
    for f in sorted(included):
        name=f.relative_to(root).as_posix()
        z.write(f,name)
        hashes.append(hashlib.sha256(f.read_bytes()).hexdigest()+'  '+name)
    z.writestr('SHA256SUMS.txt','\n'.join(hashes))
    z.writestr('START.txt','Extract the full archive to a short folder. Open world_model/loop/side_canyon/Terrain-Research.html. Click plates to expand. Direct local sources for the report and appendices are included. Nested references in historical evidence may require the full checkout. See research_1212/README.md for upstream files and reproducibility. Historical and research materials only. No publication rights implied.')
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None
    for line in hashes:
        digest,name=line.split('  ',1)
        assert hashlib.sha256(z.read(name)).hexdigest()==digest
    print(h.stat().st_size,archive.stat().st_size,len(hashes),h.read_text('utf8').count('data:image'))

