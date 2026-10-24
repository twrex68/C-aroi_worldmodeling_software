"""Finish artifact-tool workbook with one large, streaming XLSX worksheet; no terrain producer changes."""
from pathlib import Path
import tempfile
from zipfile import ZipFile
from xml.sax.saxutils import escape
import json

root=Path(__file__).resolve().parents[4]
folder=root/'Review/overlays and ai output/LP_target_manifest_20261019'
base=folder/'LP_feature_target_manifest_base.xlsx'
out=Path(tempfile.gettempdir())/'LP_feature_target_manifest_staging.xlsx'
rows=json.loads((folder/'LP_feature_manifest.json').read_text(encoding='utf-8'))['tabs']['Fjord branches']
cols=['id','native_y','native_x','lat','lon','tier','role','parent_id','length_km','plate','standing']
target='xl/worksheets/sheet11.xml'
with ZipFile(base) as zin, ZipFile(out,'w') as zout:
    template=zin.read(target).decode('utf-8'); prefix,suffix=template.split('</x:sheetData>',1)
    for info in zin.infolist():
        if info.filename!=target:
            zout.writestr(info,zin.read(info.filename))
            continue
        parts=[prefix]
        for i in range(2,len(rows)+2):
            row=rows[i-2]; cells=[]
            for j,key in enumerate(cols):
                v=row.get(key)
                if v is None or v=='': continue
                addr=f'{chr(65+j)}{i}'
                if isinstance(v,(int,float)):
                    cells.append(f'<x:c r="{addr}"><x:v>{v}</x:v></x:c>')
                else:
                    cells.append(f'<x:c r="{addr}" t="inlineStr"><x:is><x:t>{escape(str(v))}</x:t></x:is></x:c>')
            parts.append(f'<x:row r="{i}">'+''.join(cells)+'</x:row>')
        parts.append('</x:sheetData>'+suffix)
        zout.writestr(info,''.join(parts).encode('utf-8'))
final=folder/'LP_feature_target_manifest.xlsx'
final.write_bytes(out.read_bytes())
print(final, 'rows',len(rows),'bytes',final.stat().st_size)
