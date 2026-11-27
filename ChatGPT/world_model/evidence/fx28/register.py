"""Bind Markdown-wrapped October quotations to exact character offsets in their original files."""
import argparse
import sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
FR=HERE.parent/'fr28'
sys.path.insert(0,str(HERE.parent/'rg28'))
import importlib.util
spec=importlib.util.spec_from_file_location('registry_helpers',HERE.parent/'rg28/register.py')
helpers=importlib.util.module_from_spec(spec)
spec.loader.exec_module(helpers)
REG,ROOT,save,read,digest,write_registry=helpers.REG,helpers.ROOT,helpers.save,helpers.read,helpers.digest,helpers.write_registry

def run(out):
    parent=read(FR/'BINDING_INPUTS.json')
    doc=read(REG)
    rows={r['obligation_id']:r for r in doc['obligations']}
    packet=HERE/'VERIFIED_PASSAGES.md'
    ref=packet.relative_to(ROOT).as_posix()
    text=['# Verified October fjord rulings','','Each passage joins the Markdown lines of its original quotation. Exact source positions for every segment are in the corresponding registry row.','']
    keys=[]
    for key in parent['fjord_obligations']:
        row=rows[key]
        if row['source_file']==ref:
            segment=row['author_quote_sources'][0]
            original,start=segment['source_file'],segment['source_line']
        else:
            original,start=row['source_file'],row['source_line']
        words=row['author_verbatim']
        content=(ROOT/original).read_text(encoding='utf-8-sig')
        if words in content:
            continue
        lines=content.splitlines()
        parts=[]
        for idx in range(start-1,len(lines)):
            line=lines[idx]
            assert line.startswith('> ')
            col=4 if idx==start-1 else 2
            value=line[col:].removesuffix('"*')
            parts.append(dict(source_file=original,source_line=idx+1,column=col+1,text=value))
            if line.endswith('"*'):break
        assert ' '.join(s['text'] for s in parts)==words
        text.extend(['## '+row['source_id'],'','> '+words,''])
        row.update(source_file=ref,source_line=len(text)-1,author_quote_sources=parts)
        keys.append(key)
    assert len(keys)==5
    output='\n'.join(text)+'\n'
    if packet.exists():
        assert packet.read_text(encoding='utf-8')==output
    else:
        packet.write_bytes(output.encode())
    if digest(REG)==parent['registry_sha256']:write_registry(doc)
    else:assert doc==read(REG)
    carry=HERE/'CARRY_OVER_LP.json'; prev=FR/'CARRY_OVER_LP.json'
    save(carry,dict(read(prev),registry_sha256=digest(REG),prior_inventory_sha256=digest(prev)))
    manifest=HERE/'BINDING_INPUTS.json'
    files=dict(parent['files'])
    for p in (packet,carry):files[p.relative_to(ROOT).as_posix()]=digest(p)
    save(manifest,dict(parent,registry_sha256=digest(REG),prior_manifest_sha256=digest(FR/'BINDING_INPUTS.json'),files=files))
    save(HERE/'OBLIGATIONS_READBACK.json',dict(read(FR/'OBLIGATIONS_READBACK.json'),binding_inputs_sha256=digest(manifest)))
    out.mkdir(exist_ok=True,parents=True)
    save(out/'CHECK.json',dict(status='PASS',exact_source_rows=keys,registry_rows=len(rows),registry_sha256=digest(REG)))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',required=True,type=Path)
    args,_=p.parse_known_args();run(args.out)
