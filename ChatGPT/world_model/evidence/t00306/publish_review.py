"""Prepare the author's copy from the independently verified ODT and district roster."""
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED, ZIP_STORED
from xml.etree import ElementTree as ET
import os
from world_model.harness.order_release import D
from world_model.harness.replay_release import REPO,read,digest,require
from document import NS,q,sub
verified=read(D/'verify_r2/out/READBACK.json')
src=REPO/verified['review']
order=read(src/'ORDER.json')
contacts=read(src/'CONTACTS.json')
require(all(digest(src/k)==v for k,v in verified['outputs'].items()),'Checked review changed')
for prefix,url in NS.items():ET.register_namespace(prefix,url)
with ZipFile(src/'RECEIVING_ORDER.odt') as z:
    doc=ET.fromstring(z.read('content.xml'))
    manifest=ET.fromstring(z.read('META-INF/manifest.xml'))
body=doc.find('.//'+q('office:text'))
for a in body.iter(q('text:a')):
    href=a.attrib[q('xlink:href')]
    a.set(q('xlink:href'),Path(os.path.relpath((src/href).resolve(),D)).as_posix())
cut=next(i for i,p in enumerate(body) if p.text=='How to use the remaining contacts')
body[cut].set(q('text:style-name'),'NewPage')
body[cut].text='Contact decisions and supporting records'
i=cut+1
def insert(value):
    global i
    p=ET.Element(q('text:p'),{q('text:style-name'):'Body'})
    p.text=value;body.insert(i,p);i+=1
insert('Nine contacts have opposite directions along distinct drawn reaches. Keep the participating reaches separate in the order. '+
       ', '.join(c['a'][3:]+'/'+c['b'][3:] for c in contacts if c['opposite_reach_directions'])+'.')
insert('The outstanding geographic decisions are batched below. Each district has a unique ROUTE-LP-E identifier and its own candidate waters, corridors and contact IDs in ROWS.json.')
for group,ids in order['decisions'].items():
    insert(order['decision_groups'][group]+'  '+', '.join(v[3:] for v in ids)+'.')
links=[p for p in body if p.find(q('text:a')) is not None]
links=links[3:]
labels={'Frontages':'714 checked coastal frontages','Divergence':'Two lake outlets','Bank':'24/74 bank handoff',
    'Corprey':'Authored Kunis crossing','Blocks':'Block inventory','Network':'Signed main-river lines','Network Check':'District binding checks',
    'Dispatch':'T002S native readback','P11':'P11 lake handoff','Coast Check':'D15 outlet checks','Seam':'E008/E024 seam','Passage':'Minith passage'}
for p in links:body.remove(p)
for offset in range(0,len(links),3):
    line=sub(body,'text:p',**{'text:style-name':'Body'})
    for j,p in enumerate(links[offset:offset+3]):
        a=p.find(q('text:a'));a.text=labels.get(a.text,a.text);a.tail='   |   ' if j<2 and offset+j+1<len(links) else None;line.append(a)
# Include conventional ODF styles and metadata parts for Writer readers.
styles=ET.Element(q('office:document-styles'),{q('office:version'):'1.2'})
sub(styles,'office:styles')
meta=ET.Element(q('office:document-meta'),{q('office:version'):'1.2'})
sub(meta,'office:meta')
for file in ('styles.xml','meta.xml'):sub(manifest,'manifest:file-entry',**{'manifest:full-path':file,'manifest:media-type':'text/xml'})
out=D/'RECEIVING_ORDER.odt'
with ZipFile(out,'x') as z:
    z.writestr('mimetype','application/vnd.oasis.opendocument.text',compress_type=ZIP_STORED)
    for f,elem in [('content.xml',doc),('META-INF/manifest.xml',manifest),('styles.xml',styles),('meta.xml',meta)]:
        z.writestr(f,ET.tostring(elem,encoding='utf-8',xml_declaration=True),compress_type=ZIP_DEFLATED)
with ZipFile(out) as z:
    root=ET.fromstring(z.read('content.xml'));require(z.testzip() is None and
        all((D/a.attrib[q('xlink:href')]).is_file() for a in root.iter(q('text:a'))),'Author copy link or ZIP readback')
print(out)
