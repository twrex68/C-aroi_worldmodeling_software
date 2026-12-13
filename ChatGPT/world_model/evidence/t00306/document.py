"""Small ODF Writer report with relative evidence links and explicit page breaks."""
import os
from xml.etree.ElementTree import Element, SubElement, tostring
from zipfile import ZipFile, ZIP_DEFLATED, ZIP_STORED
from world_model.harness.replay_release import REPO

NS={'office':'urn:oasis:names:tc:opendocument:xmlns:office:1.0','text':'urn:oasis:names:tc:opendocument:xmlns:text:1.0',
'style':'urn:oasis:names:tc:opendocument:xmlns:style:1.0','fo':'urn:oasis:names:tc:opendocument:xmlns:xsl-fo-compatible:1.0',
'xlink':'http://www.w3.org/1999/xlink','manifest':'urn:oasis:names:tc:opendocument:xmlns:manifest:1.0'}
def q(s):
    a,b=s.split(':');return '{'+NS[a]+'}'+b
def sub(p,tag,**attr):
    return SubElement(p,q(tag),{q(k):str(v) for k,v in attr.items()})

def document(path,order,rows,contacts):
    root=Element(q('office:document-content'),{q('office:version'):'1.2'})
    styles=sub(root,'office:automatic-styles')
    for name,size,top,color,new in [('Title',23,'0.12in','#123d4a',False),('Section',16,'0.15in','#123d4a',False),
            ('NewPage',18,'0in','#123d4a',True),('Body',10,'0.05in','#202a2c',False)]:
        st=sub(styles,'style:style',**{'style:name':name,'style:family':'paragraph'})
        args={'fo:margin-top':top,'fo:margin-bottom':'0.04in'}
        if new:args['fo:break-before']='page'
        sub(st,'style:paragraph-properties',**args)
        sub(st,'style:text-properties',**{'fo:font-size':str(size)+'pt','fo:color':color,'fo:font-weight':'normal' if name=='Body' else 'bold'})
    body=sub(sub(root,'office:body'),'office:text')
    def par(value,style='Body'):
        sub(body,'text:p',**{'text:style-name':style}).text=value
    def link(label,target):
        p=sub(body,'text:p',**{'text:style-name':'Body'})
        href=os.path.relpath(target,path.parent).replace(os.sep,'/')
        sub(p,'text:a',**{'xlink:href':href,'xlink:type':'simple'}).text=label
    par('LP district receiving order','Title')
    par('LP-T003  |  6 December 2026  |  Review of 105 instances and 111 mapped contacts')
    par('First reachable land','Section')
    for i,why in order['first_physical'].items():par(i+'   '+'. '.join(why)+'.')
    par('Earlier 50 m frontage readbacks also establish local land draining to open coast in '+', '.join(order['frontage_first'])+'. Across the two evidence sets, '+str(len(order['review_frontier_union']))+' distinct districts have a local terminal witness.')
    par('A district may occur on several independent reaches. These entries identify bounded receiving ground. Establishing the build order for any entire district still requires its other catchments and exits.')
    par('P12 and P14','Section')
    for basin in ['p12','p14']:
        c=order['strip_plans'][basin+'_30']; other=order['strip_plans'][basin+'_80']
        par(basin.upper()+'   '+' → '.join(reversed(c['source_to_shore']))+' in downstream-first order on the trunk. '
            +str(c['finite'])+' finite cells, including one marine cell. The two span choices have '+str(c['tiles'])+' and '+str(other['tiles'])+' tiles.')
        for e in c['crossings']:par(str(len(e['pairs_yx']))+' physical donor steps from '+e['donor']+' into '+e['receiver']+'.')
    par('Coverage and decisions','Section')
    par(str(sum(bool(r['basins']) for r in rows))+' districts intersect ruled source basins. '+str(sum(bool(r['marked_reaches']) for r in rows))+
        ' intersect registered main-river guides. '+str(sum(bool(c['guide_transitions']) for c in contacts))+' mapped contacts have a guide crossing and '+
        str(sum(bool(c['physical_transitions']) for c in contacts))+' have a bounded physical crossing. Counts overlap.')
    par('Every row has a named decision for the remaining ground. The frozen subtype status is carried verbatim. LP-T004, terrain production and full attempts 26/27 remain held.')
    for label,file in [('Districts, receivers and decision IDs','ROWS.json'),('Contact evidence and crossings','CONTACTS.json'),('Ordered reaches, applicable rulings and evidence paths','ORDER.json')]:link(label,path.parent/file)
    par('Downstream-first order on the authored rivers','NewPage')
    par('The 19 directed branches join at their drawn confluences or through their receiving lake. Numbers below are dependency levels. Equal levels on different branches can be reviewed together. District sequences follow the registered line through 96-pixel blocks. An open block has no ledger owner. Fine bends and writer assignments remain local decisions.')
    par('At the first authored-guide level the registered line intersects '+', '.join(order['first_marked'])+'. Nine mapped borders carry marks in opposite directions on separate reaches.')
    for eid,p in sorted(order['marked'].items(),key=lambda kv:(kv[1]['steps'][0]['level'],kv[0])):
        names=[s['owner'].replace('LP-','') if s['owner'] else 'open block' for s in p['steps']]
        par(eid+'   '+str(p['steps'][0]['level'])+'–'+str(p['upstream_level'])+'   '+' → '.join(names)+'   |   receives downstream at '+(', '.join(p['downstream_edges']) or p['receiver']))
    par('Basin, lake and coastal handoffs','NewPage')
    for code,c in order['basin_controls'].items():
        if c['legs']:
            ends=[l.get('receiver_basin') or ' '.join(str(v) for v in [l.get('direction',''),l.get('receiver_kind',''),l.get('named_water_body',''),l.get('ledger_point_yx','')] if v) for l in c['legs']]
        else:ends=[c['status']]
        par(code+'   '+', '.join(ends)+'   |   source overlaps '+(', '.join(order['basin_source_owners'].get(code,[])) or 'outside ledger ownership'))
    par('P11 connects to native lake 2, which retains separate seaward valleys. P9 has 274 eligible source cells in the verified reach and 704 outstanding. P7 has a verified lower approach, with the mountain source upstream still open. P2 ends internally. Five Riftlands exceptions retain their own rules.')
    par('Saral feeds Carrand. Wuran and Osul combine before joining the northbound Carrand reach at the main confluence, followed by the falls and sea. Navigation in both directions describes vessel movement. Libera and Kunis connect across the LP and Arisca–Ulthwain overlap to Minith.')
    par('How to use the remaining contacts','Section')
    par('The two D15 outlets cross into wet cells on the D01 side. The opposite historical direction leads to land sinks. At E008/E024, attempt 26 verified 60 current and 62 historical donors against pilot sink assignments. This eastern E008 face is hinterland. Shared ridges, passes, named beds and historical graph crossings carry their original evidence grades.')
    par('Sana Ger reaches Libera from block 59/23 outside the frozen district roster. The registry reports 20 unlocated obligations and 15 unresolved route corridors. The two T002S trials verify specific ground within that wider uncertainty.')
    for k in ['frontages','divergence','bank','corprey','blocks','network','network_check','dispatch','p11','coast_check','seam','passage']:link(k.replace('_',' ').title(),REPO/order['sources'][k]['path'])
    manifest=Element(q('manifest:manifest'),{q('manifest:version'):'1.2'})
    typ='application/vnd.oasis.opendocument.text'
    for file,mime in [('/',typ),('content.xml','text/xml')]:sub(manifest,'manifest:file-entry',**{'manifest:full-path':file,'manifest:media-type':mime})
    with ZipFile(path,'x') as z:
        z.writestr('mimetype',typ,compress_type=ZIP_STORED)
        for f,elem in [('content.xml',root),('META-INF/manifest.xml',manifest)]:z.writestr(f,tostring(elem,encoding='UTF-8',xml_declaration=True),compress_type=ZIP_DEFLATED)
