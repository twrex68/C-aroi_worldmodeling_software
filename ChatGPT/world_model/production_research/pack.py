import zipfile,hashlib,json,csv,re
from pathlib import Path
from pypdf import PdfReader
p=Path.cwd()
root=p.parents[2]
sources=list(csv.reader(open('Citations.csv',encoding='utf-8-sig')))[1:]
files={(p/stem).resolve() for stem in ['Terrain.odt','Terrain.pdf','Capacity.ods','Citations.csv','WATER-BRANCHES.csv','water_inventory.py','check.py','extract.py','workbook.mjs','fig.py','report.py','preview.py','pages.json','pack.py','PLAN.md','LOWLAND.md','WORLD.md','RELIEF.md','WATER.md','MARINE.md','DELIVERY.md']}
files.update((p/t.split('#')[0]).resolve() for _,_,t in sources if not t.startswith('http'))
for f,h in json.loads(Path('sheets.json').read_text())['Sources'][3]:
 path=(p.parent/f).resolve();assert hashlib.sha256(path.read_bytes()).hexdigest()==h
 files.add(path)
files.update((p.parent/'loop/side_canyon').glob('*.md'))
files.update((p.parent/'loop/side_canyon/research_1212').glob('*.png'))
files.update((p.parent/'loop/side_canyon/research_1212').glob('*.py'))
files.update((p.parent/'loop/side_canyon/research_1212/expected').glob('*.json'))
files.add(p.parent/'loop/side_canyon/research_1212/README.md')
pdf=PdfReader('Terrain.pdf')
t=pdf.pages[0].extract_text()
pages=json.loads(Path('pages.json').read_text())
print(t[600:1070])
for i,pg in enumerate(pages):
 assert re.search('CHAPTER\\s+%02d'%(i+1),pdf.pages[pg-1].extract_text())
 assert re.search('(?<!\\d)'+str(pg)+'(?!\\d)',t)
for f in files:
 assert f.is_file() and f.is_relative_to(root),f
text="""Cëaroi production study • 12 December 2026

Extract the archive to a short directory so that project citations keep their relative locations. The reading copies are in ChatGPT/world_model/production_research. Open Terrain.pdf or Terrain.odt and Capacity.ods. See Citations.csv for direct URLs and source paths with section or line references where available.

This archive contains private project evidence. It has not been sent to anyone. Review source rights and local paths before external distribution. No external solver or production dataset is licensed or provided by this package. Direct citations and input records are included. Follow-on references within historical evidence may require the original checkout, external drives or public sites. The prior canyon report is historical context. Its full numerical reproduction package is separate.

Audit steps
1. Verify SHA256SUMS.txt from the archive root. A SHA-256 identifies the supplied bytes and does not establish their scientific correctness.
2. Work in a fresh extracted copy. In ChatGPT/world_model/production_research run python extract.py and python check.py to verify saved spreadsheet rows against the source records. The data extraction and ODS check use Python 3. The water_inventory.py program is for the optional branch inventory. Paths in the project evidence are relative to the original worktree.
3. Rates derives historical area throughput from receipt rows. Vary the blue inputs on Capacity for a planning scenario. A missing measured rate should continue to show Unmeasured. No accepted-throughput measurement is inferred from elapsed receipts.
4. The intermediate report inputs and builder scripts are for inspection. Regenerating the report requires the document libraries python-docx, pypdf, pypdfium2, Pillow, Matplotlib, NumPy, and LibreOffice. Regenerating the spreadsheet requires the JS artifact-tool dependency and LibreOffice. The finished files can be read without these build tools.
"""
with zipfile.ZipFile('Production-Audit.zip','w',zipfile.ZIP_DEFLATED) as z:
 hh=[]
 for f in sorted(files):
  name=f.relative_to(root).as_posix()
  b=f.read_bytes()
  z.writestr(name,b)
  hh.append(hashlib.sha256(b).hexdigest()+'  '+name)
 z.writestr('START.txt',text)
 z.writestr('SHA256SUMS.txt','\n'.join(hh))
with zipfile.ZipFile('Production-Audit.zip') as z:
 assert z.testzip()==None
 for line in hh:
  h,f=line.split('  ',1)
  assert hashlib.sha256(z.read(f)).hexdigest()==h
 print(len(hh),Path('Production-Audit.zip').stat().st_size,len(pdf.pages))

