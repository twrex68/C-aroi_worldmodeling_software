"""Build native OpenDocument research deliverables and compare a fresh Calc export."""
import unicodedata, argparse, csv, hashlib, json, os, re, subprocess, sys, traceback, textwrap
from pathlib import Path
from xml.sax.saxutils import escape, quoteattr
from xml.etree import ElementTree as ET
from zipfile import ZipFile
from PIL import Image

parser = argparse.ArgumentParser()
for k in ('root','work','out'):
    parser.add_argument('--'+k,type=Path)
a=parser.parse_args()
out=a.out
out.mkdir()
a.work.mkdir(exist_ok=True)
sys.excepthook=lambda *exc:(out/'failure.txt').write_text(''.join(traceback.format_exception(*exc)),encoding='utf8')
src=Path(__file__).resolve().parent
def read(name):
    return (src/name).read_text(encoding='utf-8-sig').strip()
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
def command(*args):
    p=subprocess.run(list(map(str,args)), capture_output=True,timeout=34,creationflags=subprocess.CREATE_NO_WINDOW)
    if p.returncode:
        raise RuntimeError(str(args)+repr((p.returncode,p.stderr,p.stdout)))
    return (p.stdout+p.stderr).decode('mbcs','replace')
# Keep LibreOffice extension paths inside Win32 limits. Dedicated profile only.
profile_dir=Path(os.environ['CEAROI_ROOT'])/('.lo-reset15-'+out.parent.name)
profile_dir.mkdir()
os.environ.update(SAL_DISABLESKIA='1',SAL_DISABLE_OPENCL='1',MAX_CONCURRENCY='1')
office=Path('C:/Program Files/LibreOffice/program/soffice.com')
def convert(file,kind):
    profile=profile_dir.as_uri()
    return command(office,'-env:UserInstallation='+profile,'--headless','--norestore','--nofirststartwizard','--convert-to',kind,'--outdir',out,file)
names={p:'urn:oasis:names:tc:opendocument:xmlns:'+p+':1.0' for p in ['office','style','text','table']}
names.update(fo='urn:oasis:names:tc:opendocument:xmlns:xsl-fo-compatible:1.0',xlink='http://www.w3.org/1999/xlink')
def flat(name,kind,styles,body,master=''):
    path=a.work/(name+('.fods' if kind=='spreadsheet' else '.fodt'))
    ns=' '.join('xmlns:'+p+'="'+u+'"' for p,u in names.items())
    xml=f'''<?xml version="1.0" encoding="UTF-8"?>
<office:document {ns} office:version="1.3" office:mimetype="application/vnd.oasis.opendocument.{kind}">
<office:styles/><office:automatic-styles>{styles}</office:automatic-styles>{master}
<office:body><office:{kind}>{body}</office:{kind}></office:body></office:document>'''
    ET.fromstring(xml)
    path.write_text(xml,encoding='utf8')
    return path
def style(key,family,props,extra=''):
    return f'<style:style style:name="{key}" style:family="{family}" {extra}>{props}</style:style>'
def font(size,color,bold=False):
    wt='bold' if bold else 'normal'
    return f'<style:text-properties fo:font-family="Calibri" fo:font-size="{size}pt" fo:font-weight="{wt}" fo:color="{color}"/>'
book=json.loads(read('library.json'))
pages=(read('proposal.txt')+'\n===\n'+read('review.txt')).split('\n===\n')
def paragraph(key,s):
    return f'<text:p text:style-name="{key}">{escape(s)}</text:p>'
def document():
    styles='''<style:page-layout style:name="sheet"><style:page-layout-properties fo:page-width="8.5in" fo:page-height="11in" fo:margin-left="0.85in" fo:margin-right="0.85in" fo:margin-top="0.73in" fo:margin-bottom="0.65in"/><style:footer-style><style:header-footer-properties fo:min-height="0.32in" fo:margin-top="0.12in"/></style:footer-style></style:page-layout>'''
    for key,size,color,bold,top,bot in [('start',10,'#086C6B',1,0,8),('section',10,'#086C6B',1,0,8),('title',24,'#143448',1,0,10),('sub',13,'#076866',1,8,2),('body',11.5,'#233947',0,0,5),('foot',9,'#536C78',0,2,0)]:
        br='fo:break-before="page"' if key=='section' else ''
        styles+=style(key,'paragraph',f'<style:paragraph-properties {br} fo:margin-top="{top}pt" fo:margin-bottom="{bot}pt" fo:line-height="114%"/>'+font(size,color,bold),'style:master-page-name="Standard"' if key=='start' else '')
    master='''<office:master-styles><style:master-page style:name="Standard" style:page-layout-name="sheet"><style:footer><text:p text:style-name="foot">CËAROI     /     TERRAIN RESEARCH      •      15 DEC 2026      /      PROPOSAL                       <text:page-number/>  /  <text:page-count/></text:p></style:footer></style:master-page></office:master-styles>'''
    body=''
    for i,page in enumerate(pages):
        label,title,*rest=page.splitlines()
        body+=paragraph('section' if i else 'start','CËAROI     /     '+label)+paragraph('title',title)
        for line in rest:
            body+=paragraph('sub' if line.startswith('!') else 'body',line.lstrip('!'))
    return flat('Terrain-architecture','text',styles,body,master)
widths={'Sources':[1.5,4.3,7,4.9,4.4,5.3,9,8,9,2,5.6],'Searches':[1.6,4.1,10,6,8,9],'Vocabulary':[5,11,5,9],'Reuse':[1.5,10,4,10,10],'Decisions':[7,5,8,9,8]}
def workbook():
    styles=body=filters=''
    for key,bg,color,bold in [('h','#183D50','#FFFFFF',1),('e','#F0F6F6','#1C3747',0),('o','#FFFFFF','#1C3747',0),('k','#D7ECE7','#075D59',1)]:
        styles+=style(key,'table-cell',f'<style:table-cell-properties fo:background-color="{bg}" fo:wrap-option="wrap" style:vertical-align="middle" fo:padding="0.10cm"/>'+font(10,color,bold))
    for sheet,rows in book.items():
        ws=widths[sheet]
        assert all(len(row)==len(ws) for row in rows)
        body+=f'<table:table table:name="{sheet}">'
        for j,width in enumerate(ws):
            key=sheet+str(j)
            styles+=style(key,'table-column',f'<style:table-column-properties style:column-width="{width}cm"/>')
            body+=f'<table:table-column table:style-name="{key}"/>'
        for i,row in enumerate(rows):
            key='row'+sheet+str(i)
            lines=max(len(textwrap.wrap(v,width=max(4,int(w*4.7)))) for w,v in zip(ws,row))
            height=max(1.1,lines*0.47+0.38)
            styles+=style(key,'table-row',f'<style:table-row-properties style:row-height="{height:.2f}cm" style:use-optimal-row-height="false"/>')
            if i==0: body+='<table:table-header-rows>'
            body+=f'<table:table-row table:style-name="{key}">'
            for j,v in enumerate(row):
                st='h' if not i else ('k' if not j else ('e' if i%2==0 else 'o'))
                entry=escape(v)
                if v.startswith('https://'):
                    entry=f'<text:a xlink:type="simple" xlink:href={quoteattr(v)}>{entry}</text:a>'
                body+=f'<table:table-cell table:style-name="{st}" office:value-type="string"><text:p>{entry}</text:p></table:table-cell>'
            body+='</table:table-row>'
            if i==0:body+='</table:table-header-rows>'
        body+='</table:table>'
        filters+=f'<table:database-range table:name="Filter{sheet}" table:target-range-address="{sheet}.A1:{sheet}.{chr(64+len(ws))}{len(rows)}" table:display-filter-buttons="true"/>'
    return flat('Terrain-sources','spreadsheet',styles,body+'<table:database-ranges>'+filters+'</table:database-ranges>')
def validate():
    records={r[0] for r in book['Sources'][1:]}
    assert len(records)==len(book['Sources'])-1
    assert all(r[9] in {q[0] for q in book['Searches'][1:]} and r[8].startswith('https://') for r in book['Sources'][1:])
    assert set(re.findall(r'\bS\d\d\b',' '.join(pages)))<=records
    assert set(re.findall(r'\bP\d\d\b',' '.join(pages)))<={r[0] for r in book['Reuse'][1:]}
    assert len({r[3] for r in book['Sources'][1:] if r[3]!='—'})==sum(r[3]!='—' for r in book['Sources'][1:])
    for name in ['library.json','proposal.txt','review.txt','run_job.ps1','OBLIGATIONS.json','worker.py','scope.txt']:
        assert digest(src/name)==declared[name],name
declared=json.loads(read(out.parent.name+'_inputs.json'))
validate()
odt=out/'Terrain-architecture.odt'
ods=out/'Terrain-sources.ods'
pdf=odt.with_suffix('.pdf')
# Preserve the native cell text and styles directly. Calc is the independent reader.
def pack_sheet(path,target):
    xml=path.read_text(encoding='utf8')
    xml=xml.replace('office:document ', 'office:document-content ',1).replace('</office:document>', '</office:document-content>')
    xml=xml.replace(' office:mimetype="application/vnd.oasis.opendocument.spreadsheet"','').replace('<office:styles/>','')
    mime='application/vnd.oasis.opendocument.spreadsheet'
    manifest=f'''<?xml version="1.0" encoding="UTF-8"?>
<manifest:manifest xmlns:manifest="urn:oasis:names:tc:opendocument:xmlns:manifest:1.0" manifest:version="1.3">
<manifest:file-entry manifest:full-path="/" manifest:media-type="{mime}" manifest:version="1.3"/>
<manifest:file-entry manifest:full-path="content.xml" manifest:media-type="text/xml"/>
</manifest:manifest>'''
    with ZipFile(target,'w') as z:
        z.writestr('mimetype',mime)
        z.writestr('content.xml',xml,compress_type=8)
        z.writestr('META-INF/manifest.xml',manifest,compress_type=8)
pack_sheet(workbook(),ods)
logs=[convert(document(),'odt')]
assert ods.exists() and odt.exists(),logs
logs.extend([convert(odt,'pdf'),convert(ods,'csv:Text - txt - csv (StarCalc):44,34,76,1,,0,false,true,true,false,false,-1')])
rows_read={}
for sheet,rows in book.items():
    path=out/('Terrain-sources-'+sheet+'.csv')
    with path.open(encoding='utf-8-sig',newline='') as f:
        observed=list(csv.reader(f))
    assert len(observed)==len(rows),(sheet,len(observed),len(rows))
    for ix,(left,right) in enumerate(zip(observed,rows)):
        assert left==right,(sheet,ix,[(x,y) for x,y in zip(left,right) if x!=y][:2],len(left),len(right))
    rows_read[sheet]=[len(rows)-1,len(rows[0])]
with ZipFile(ods) as z:
    root=ET.fromstring(z.read('content.xml'))
    assert len(root.findall('.//table:database-range',names))==len(book)
    links=len(root.findall('.//text:a',names))
    assert links>=len(book['Sources'])-1
sys.path.append(str(Path.home()/'.cache/codex-runtimes/codex-primary-runtime/dependencies/python/Lib/site-packages'))
from pypdf import PdfReader
texts=[page.extract_text() for page in PdfReader(pdf).pages]
assert len(texts)==len(pages),(len(texts),len(pages),[p[:50] for p in texts])
norm=lambda s:re.sub(r'[^a-z0-9]','',unicodedata.normalize('NFKC',s.lower()))
missing=[(ix,line[:62]) for ix,(p,t) in enumerate(zip(pages,texts)) for line in p.splitlines() if line and norm(line) not in norm(t)]
command('pdftoppm','-scale-to','460','-png',pdf,a.work/'page')
photo=Image.new('RGB',(4*366,((len(pages)+3)//4)*470),'#bccbd0')
for i,f in enumerate(sorted(a.work.glob('page-*.png'))):
    with Image.open(f) as im: photo.paste(im,((i%4)*366+5,i//4*470+5))
photo.save(out/'proof.png')
assert not missing,missing
report=dict(profile_bytes=sum(f.stat().st_size for f in profile_dir.rglob('*') if f.is_file()),verified=True,native_export=logs,rows_excluding_header_and_columns=rows_read,links=links,rendered_pages=len(texts),all_source_lines_found=True,sha256={f.name:digest(f) for f in (ods,odt,pdf)})
(out/'verify.json').write_text(json.dumps(report,indent=2),encoding='utf8')
