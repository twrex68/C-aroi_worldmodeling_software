"""Draw one source-registered proposal for the northern edge of the LP-E021 substrate."""
import json
import os
from pathlib import Path
import traceback

from PIL import Image, ImageDraw

from world_model.obligations import declared
from geometry import BBOX, arguments, file_hash, read_inputs
from map_art import (BASE, CANDIDATE, DISTRICT, INK, LIMIT, MUTED, OUTLINE, PAPER,
                     RULE, SHORE, Map, drawtext, shore_tree, text_wrap)


def sheet_index(pen, bbox):
    # Locator in the 8,192 x 7,572 native sheet frame. No off-window geometry is loaded.
    left,top,width,height=1640,23,120,94
    pen.rectangle((left,top,left+width,top+height),fill='#e9ebdf',outline=RULE,width=2)
    y0,x0,y1,x1=bbox
    pen.rectangle((left+width*x0/8192,top+height*y0/7572,left+width*x1/8192,top+height*y1/7572),
                  outline=INK,width=3,fill='#e6cdae')
    drawtext(pen,(left+width/2,top+height+5),'LP sheet',16,MUTED,anchor='mt')


def legend(pen,x,y,kind,label):
    if kind=='line':
        pen.line((x,y+13,x+37,y+13),fill=LIMIT,width=5)
    elif kind=='lake':
        pen.rectangle((x,y+4,x+37,y+22),fill='#e3e9d9',outline=SHORE,width=1)
        for n in range(1,4):
            pen.line((x+n*9-7,y+21,x+n*9+4,y+5),fill=SHORE,width=2)
    else:
        pen.rectangle((x,y+4,x+37,y+22),fill=kind,outline=OUTLINE,width=1)
    drawtext(pen,(x+47,y+13),label,21,INK,anchor='lm')


def map_labels(m, detail=False):
    d=m.display
    # Every leader starts on its own source shape. Optional features need enough visible area.
    lakes=((1,'Carrand',4,-7),(2,'Lake Saral',-12,-28),(3,'Wuran',-20,-13),(4,'Osul',-18,-9))
    for n,name,dx,dy in lakes:
        mask=d['lakes']==n
        if mask.sum()>100:
            m.label(name,mask,dx,dy,water=True,size=22 if detail else 19)
    ranges=((3,'Kav Oritha',-18,30),(4,'Kav Alar',32,0),
            (5,'Num Ista',-24,-9),(1,'Shieldwall',-3,8))
    for n,name,dx,dy in ranges:
        mask=d['ranges']==n
        if mask.sum()>110:
            m.label(name,mask,dx,dy,size=21 if detail else 17)
    if not detail:
        m.label('LP-8',d['lp8'] & d['dry'],30,-7,size=18)
        m.label('LP-E021',d['district'] & d['dry'] & ~d['selected'],0,0,size=19)


def draw_plate(layers, select, lines, doc):
    page=Image.new('RGB',(1800,1290),PAPER)
    pen=ImageDraw.Draw(page)
    drawtext(pen,(52,35),'LISHAN AND PALANTINE   /   LP-E021',23,MUTED,bold=True)
    drawtext(pen,(48,64),'Northern limit of the risen sea floor',64,INK,serif=True)
    drawtext(pen,(53,151),doc['deck'],25,MUTED)
    sheet_index(pen,BBOX)
    pen.line((52,201,1748,201),fill=RULE,width=2)
    drawtext(pen,(82,221),'Regional setting',31,INK,serif=True)
    drawtext(pen,(704,221),'Proposed boundary in LP-E021',31,INK,serif=True)
    tree=shore_tree(layers)
    regional=Map(page,(79,284,630,920),BBOX,layers,select,tree)
    detail=Map(page,(697,284,1747,920),doc['detail_bbox'],layers,select,tree)
    top,left,bottom,right=doc['detail_bbox']
    regional.draw.rectangle((regional.local(top,left),regional.local(bottom,right)),outline='#655c4f',width=2)
    regional.surface(lines)
    detail.surface(lines)
    map_labels(regional)
    map_labels(detail,True)
    for note in doc['detail_labels']:
        y,x=note['anchor_yx']
        px,py=detail.local(y,x)
        detail.label_at(note['text'],px,py,*note['offset'],size=19)
    regional.scale(500)
    detail.scale(250)
    regional.frame(10)
    detail.frame(5)
    legend(pen,54,955,'line','Proposed northern limit')
    legend(pen,440,955,CANDIDATE,'Proposed E021 substrate')
    legend(pen,832,955,DISTRICT,'Other E021 land')
    legend(pen,1147,955,BASE,'LP-8')
    legend(pen,1330,955,'lake','125 mi lake country')
    pen.line((52,1012,1748,1012),fill=RULE,width=2)
    drawtext(pen,(53,1036),'Reading the line',27,INK,bold=True)
    text_wrap(pen,(53,1080),doc['reason'],812,23,MUTED,spacing=5)
    drawtext(pen,(922,1036),'For review',27,LIMIT,bold=True)
    text_wrap(pen,(922,1080),'Does the dark red line mark the northern limit you want for the risen sea floor within LP-E021?',
              810,27,INK,spacing=6)
    text_wrap(pen,(922,1188),'Hatching marks the lake-country surface treatment. It can overlap the proposed substrate.',
              800,18,MUTED,spacing=3)
    drawtext(pen,(53,1250),'LP native geography  •  26 November 2026  •  candidate for author review',17,MUTED)
    drawtext(pen,(1748,1250),'North up   /   Cëaroi distance scale',17,MUTED,anchor='ra')
    return page


def render(args):
    from boundary import proposed
    source=Path(os.environ.get('CEAROI_ROOT',args.root)).resolve(strict=True)
    declared.require_inside('lp',BBOX,root=source)
    layers=read_inputs(args.root,source)
    folder=Path(__file__).resolve().parent
    probes=[p for p in folder.glob('probe_r*/out/GEOMETRY.json')
            if json.loads((folder/(p.parents[1].name+'_owner.result.json')).read_bytes())['exit_code']==0]
    if len(probes)!=1:
        raise ValueError('Expected one successful retained geometry readback')
    probe=probes[0]
    geometry=json.loads(probe.read_bytes())
    if geometry['window']!=BBOX or geometry['source_records']!=layers['identity']:
        raise ValueError('Geometry source identities or the bounded region changed after the probe')
    selection,lines,doc=proposed(layers)
    doc.update(status='PROPOSED_FOR_AUTHOR_REVIEW', terrain_changed=False, accepted=False,
               bbox=BBOX,source_records=layers['identity'],probe_sha256=file_hash(probe))
    plate=draw_plate(layers,selection,lines,doc)
    path=args.out/'BOUNDARY.png'
    plate.save(path,format='PNG',optimize=True)
    doc['plate_sha256']=file_hash(path)
    (args.out/'CANDIDATE.json').write_text(json.dumps(doc,indent=1,ensure_ascii=False)+'\n',encoding='utf-8')


if __name__=='__main__':
    args=arguments()
    args.out.mkdir(parents=True,exist_ok=True)
    try:
        render(args)
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
