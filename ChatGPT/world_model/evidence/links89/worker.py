"""Build native OpenDocument research deliverables and compare a fresh Calc export."""
import unicodedata, argparse, csv, hashlib, json, os, re, subprocess, sys, traceback, textwrap
from pathlib import Path
from xml.sax.saxutils import escape, quoteattr
from xml.etree import ElementTree as ET
from zipfile import ZipFile
from world_model.obligations import declared

parser = argparse.ArgumentParser()
for k in ('root','work','out'):
    parser.add_argument('--'+k,type=Path)
a=parser.parse_args()
out=a.out
out.mkdir()
a.work.mkdir(exist_ok=True)
sys.excepthook=lambda *exc:(out/'failure.txt').write_text(''.join(traceback.format_exception(*exc)),encoding='utf8')
src=Path(__file__).resolve().parent
declared.require_inside('lp',[5740,5112,5929,5342],root=Path(os.environ['CEAROI_ROOT']))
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
profile_dir=Path(os.environ['CEAROI_ROOT'])/('.lo-links89-'+out.parent.name)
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
for name,v in json.loads(read('pack_inputs.json')).items():assert digest(src/name)==v
data=json.loads(read('verify_r1/out/reconciliation.json'))
summary=json.loads(read('verify_r1/out/readback.json'))
assert [x['id'] for x in data]==list(range(89))
keys=['cubic_half','cubic_full','linear_half','linear_full']
def code(i):return 'X%02d'%i
def point(v):return ', '.join(str(round(t,3)) for t in v)
def seq(v):return ' → '.join(map(code,v)) or 'No further crossing'
book={'Decision':[['LP-E031','Evidence • 15 December 2026','Interpretation'],
['Hold changes','X67 should reach X31. All 49 cubic and 70 linear full-band entries stop dry at (1280, 369).','The main regional flow is missing on the saved terrain. Preserve the current drainage until a separate ruling.'],
['Interior check','All 91 possible first interior cells near X67 return to the southern rim. The nearest first rim contact is 71.52 km from X31.','This check leaves all existing interior receivers fixed. It cannot exclude a redesigned rim, another corridor or a changed network.'],
['58 inlets','X01 and X02 have local path options in all four cases. X00, X03 and X25 depend on the case. The other 53 have none.','A local path can follow the boundary before entering or after returning. It does not establish source identity or an entire watershed.'],
['31 outlets','25 have dry feeder options in all four cases. Six depend on the case.','Six outlets return later on C2. No complete fine return sequence is proven. The registered wet axis ends inside the panel.'],
['Area','8,207 gross outgoing source units include repeat crossings. The unique upstream union has 8,048 cells.','Native areas come from the registered transform. They describe contributing land and are not water discharge.'],
['Controls','Protected basins contain 6,887 and 38,419 cells. Both sets are exact. The larger C2 crop touches the December ink envelope.','No extracted river ink inside the 64 km panel. Source gaps and registration uncertainty prevent a named identification.'],
['How to read','IDs are zero-based indices in the saved crossing list. Locations are row then column. Inlets count through routes. Outlets count fed edges.','Half and full mean 1.112 and 2.223 km search radii. Allow 50 m extra on exit. Cubic and linear refer to exterior heights only.']],
'Crossings':[['ID','Direction','Finding','Next crossings in order','C2 cells','C2 km²','Cubic half','Cubic full','Linear half','Linear full','C2 from','C2 to','Panel row, col','Binding']],
'Inlets':[['ID','Case','Next','Entering','Reach interior','Through','Dry stop','Wet','Other exit','Rim only','Possible first cells','First rim near goal','First wet']],
'Outlets':[['ID','Case','Remaining crossings','Outward edges','Fed edges','Dry starts','Nearest fed edge (m)','Halo returns','Through return pairs']]}
widths={'Decision':[4,11,12],'Crossings':[2,2.6,6.7,6.2,2.6,3.1,2.5,2.5,2.5,2.5,3.6,3.6,4.3,6.2],
'Inlets':[2,3.6,2,2.6,3,2.5,2.5,2,2.8,2.5,3.2,3.2,2.8],'Outlets':[2,3.6,6,3.2,3,3.5,4.3,3,3.6]}
for x in data:
    tag=code(x['id'])
    book['Crossings'].append([tag,x['direction'],x['finding'],seq(x['successors']),str(x['upstream']),f"{x['area_km2']:,.2f}",
        *[str(len(x[k]['domain'])) for k in keys],point(x['donor']),point(x['receiver']),point(x['grid']),x['authority']])
    for k in keys:
        d=x[k]
        if x['direction']=='in':
            f=x[k.split('_')[1]+'_interior']
            book['Inlets'].append([tag,k,code(x['successors'][0]),*[str(d[v]) for v in ('inbound','interior','through','dry_stop','wet','other_exit','rim_only')],
                                   str(f['starts']),str(f['near']),str(f['wet'])])
        else:
            book['Outlets'].append([tag,k,seq(x['successors']),str(d['outward']),str(d['fed']),str(d['dry_contributors']),
                                    str(round(d['nearest_fed_m'],1)),str(len(d['return_in_halo'])),str(len(d['reentry_pairs']))])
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
    return flat('LP-E031-crossings','spreadsheet',styles,body+'<table:database-ranges>'+filters+'</table:database-ranges>')
ods=out/'LP-E031-crossings.ods'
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
logs=[convert(ods,'csv:Text - txt - csv (StarCalc):44,34,76,1,,0,false,true,true,false,false,-1')]
rows_read={}
for sheet,rows in book.items():
    path=out/('LP-E031-crossings-'+sheet+'.csv')
    with path.open(encoding='utf-8-sig',newline='') as f:
        observed=list(csv.reader(f))
    assert len(observed)==len(rows),(sheet,len(observed),len(rows))
    for ix,(left,right) in enumerate(zip(observed,rows)):
        assert left==right,(sheet,ix,[(x,y) for x,y in zip(left,right) if x!=y][:2],len(left),len(right))
    rows_read[sheet]=[len(rows)-1,len(rows[0])]
with ZipFile(ods) as z:
    root=ET.fromstring(z.read('content.xml'))
    assert len(root.findall('.//table:database-range',names))==len(book)
report=dict(profile_bytes=sum(f.stat().st_size for f in profile_dir.rglob('*') if f.is_file()),verified=True,native_export=logs,rows_excluding_header_and_columns=rows_read,sha256=digest(ods))
(out/'verify.json').write_text(json.dumps(report,indent=2),encoding='utf8')
