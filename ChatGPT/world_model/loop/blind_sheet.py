"""Build a role-limited, metadata-free comparison sheet and a separate controller key."""
import argparse,hashlib,json,secrets
from pathlib import Path
from PIL import Image,ImageDraw
def make(panels,references,box,out,key):
    if out.parent.resolve()==key.parent.resolve():raise ValueError('Keep the key outside the reviewer folder.')
    if out.exists() or key.exists():raise FileExistsError('Use fresh output paths.')
    order=list(panels);secrets.SystemRandom().shuffle(order)
    x,y,w,h=box
    if min(w,h)<=0 or min(x,y)<0:raise ValueError('Invalid crop.')
    imgs=[]
    for tag in order:
        with Image.open(panels[tag]) as im:
            if x+w>im.width or y+h>im.height:raise ValueError('Panel does not cover the named sector.')
            imgs.append(im.convert('RGB').crop((x,y,x+w,y+h)))
    refs=[]
    for path in references:
        with Image.open(path) as im:refs.append(im.convert('RGB').copy())
    span=max([w]+[im.width for im in refs]);sheet=Image.new('RGB',(max(len(refs),3)*(span+12)+12,h+max(im.height for im in refs)+80),'#f8f6ef');d=ImageDraw.Draw(sheet)
    for i,im in enumerate(imgs):
        xx=12+i*(span+12);d.text((xx,5),chr(65+i),fill='black');sheet.paste(im,(xx,25))
    for i,im in enumerate(refs):
        xx=12+i*(span+12);d.text((xx,h+35),'Reference '+str(i+1),fill='black');sheet.paste(im,(xx,h+56))
    sheet.save(out,'PNG')
    key.write_text(json.dumps(dict(order=order, sheet_sha256=hashlib.sha256(out.read_bytes()).hexdigest())))
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('parent','anchor','candidate','out','key'):p.add_argument('--'+k,type=Path,required=True)
    p.add_argument('--reference',action='append',type=Path,required=True);p.add_argument('--box',nargs=4,type=int,required=True,metavar=('X','Y','WIDTH','HEIGHT'))
    a=p.parse_args();make({k:getattr(a,k) for k in ('parent','anchor','candidate')},a.reference,a.box,a.out,a.key)

