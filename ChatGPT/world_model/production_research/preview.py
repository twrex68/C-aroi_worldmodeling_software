from pathlib import Path
from pypdf import PdfReader
import pypdfium2 as pdf, re,json,zipfile
from PIL import Image
z=zipfile.ZipFile('Terrain.odt')
a=z.read('content.xml').decode()
print('links',a.count('xlink:href'),re.findall('xlink:href="(.*?)"',a)[:2])
doc=pdf.PdfDocument('Terrain.pdf')
r=PdfReader('Terrain.pdf')
ts=[p.extract_text() for p in r.pages]
pages=[i+1 for i,t in enumerate(ts) if re.search(r'CHAPTER\s+\d\d',t)]
print(len(ts),pages,[(i+1,len(t)) for i,t in enumerate(ts) if len(t)<540])
print([i+1 for i,t in enumerate(ts) if any(s in t for s in ['**','###','|---','http://','https://','�'])])
assert len(pages)==8
Path('pages.json').write_text(json.dumps(pages))
for start in range(0,len(ts),24):
 im=Image.new('RGB',(6*174,4*227),'#bbc4c7')
 for i in range(start,min(start+24,len(ts))):
  pic=doc[i].render(scale=.28).to_pil()
  im.paste(pic,((i-start)%6*174,(i-start)//6*227))
 im.save('preview%d.png'%start)
doc[0].render(scale=.86).to_pil().save('cover.png')
print('pdf links',sum(len(p.get('/Annots',[])) for p in r.pages))

