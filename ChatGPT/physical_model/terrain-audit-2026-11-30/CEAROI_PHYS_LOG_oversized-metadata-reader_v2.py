"""Strict bounded streaming of exactly ten omitted metadata JSONs; no payload I/O."""
import collections
import hashlib
import gzip
import shutil
import json
import re
from pathlib import Path, PureWindowsPath
from world_model.obligations import declared
from world_model.evidence.wa33.common import dispatch

SCOPE=Path('F:/LP-terrain/ChatGPT/world_model/evidence/au121/code_r66/out/CEAROI_PHYS_LOG_oversized-metadata-scope_v1.json')
ROOT=Path('C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding')
MAX_VALUE_CHARS=64*1024*1024
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        while b:=f.read(1048576):h.update(b)
    return h.hexdigest()
def reject_constant(v):raise ValueError('Nonfinite JSON constant '+v)

class Stream:
    def __init__(self,p):
        self.f=p.open(encoding='utf-8-sig');self.b='';self.pos=0;self.eof=False
        self.decoder=json.JSONDecoder(parse_constant=reject_constant)
    def fill(self):
        self.b=self.b[self.pos:];self.pos=0
        s=self.f.read(262144);self.b+=s
        if not s:self.eof=True
    def peek(self):
        while True:
            m=re.match(r'\s*',self.b[self.pos:]);self.pos+=m.end()
            if self.pos<len(self.b):return self.b[self.pos]
            if self.eof:return ''
            self.fill()
    def take(self,c):
        assert self.peek()==c,('expected delimiter',c,self.peek());self.pos+=1
    def value(self):
        self.peek()
        while True:
            try:v,end=self.decoder.raw_decode(self.b,self.pos)
            except json.JSONDecodeError:
                if self.eof:raise
                self.fill()
                if len(self.b)>MAX_VALUE_CHARS:raise ValueError('Single metadata member exceeds64MiB character bound')
                continue
            # Numeric tokens at the buffer boundary may still continue.
            if end==len(self.b) and not self.eof:self.fill();continue
            self.pos=end;return v
    def items(self):
        self.take('{');first=True
        while self.peek()!='}':
            if not first:self.take(',')
            first=False;k=self.value();assert isinstance(k,str);self.take(':')
            if self.peek()=='[':
                self.take('[');n=0
                while self.peek()!=']':
                    if n:self.take(',')
                    yield k,n,self.value();n+=1
                self.take(']');yield k,None,dict(__stream_array_count__=n)
            else:yield k,None,self.value()
        self.take('}');assert self.peek()=='','Trailing JSON content';self.f.close()

def norm(s):return str(s).replace('\\','/').casefold().rstrip('/')

def main(a):
    assert declared.record()['declaration']['no_world_region']
    assert sha(SCOPE)=='8e0d916347d202f438b4ed19af437be5a55a15f537416b44525b64552d476d96'
    scope=json.loads(SCOPE.read_text(encoding='utf-8-sig'));assert len(scope['records'])==10
    # Preserve the failed derived audit text losslessly, not a terrain payload.
    old=Path('F:/LP-terrain/ChatGPT/world_model/evidence/au121/code_r67/out/CEAROI_PHYS_LOG_oversized-metadata-documents_v1.json')
    if old.exists():
        old_sha=sha(old);old_bytes=old.stat().st_size;packed=old.with_suffix('.json.gz')
        assert not packed.exists()
        with old.open('rb') as src,gzip.open(packed,'xb',compresslevel=6) as dst:shutil.copyfileobj(src,dst,1048576)
        h=hashlib.sha256()
        with gzip.open(packed,'rb') as src:
            while block:=src.read(1048576):h.update(block)
        assert h.hexdigest()==old_sha
        (a.out/'CEAROI_PHYS_LOG_failed-metadata-output-compression_v1.json').write_text(json.dumps(dict(original_path=str(old),original_bytes=old_bytes,original_sha256=old_sha,compressed_path=str(packed),compressed_bytes=packed.stat().st_size,compressed_sha256=sha(packed),restored_sha256=h.hexdigest(),prior_failure_receipt_unchanged=True),indent=2)+'\n',encoding='utf-8')
        old.unlink()
    debt=scope['strict_unmatched'];assert len(debt)==551
    lookup={norm((ROOT if r['root']=='PROJECT' else Path('F:/LP-terrain'))/r['path']):r for r in debt}
    docs=[];matches=[];reference_count=0
    ext=re.compile(r'\.(?:npy|npz|tif|tiff|vrt|gpkg|gpx|shp|nc|h5|hdf5|json|csv|py)$',re.I)
    relevant=re.compile(r'path|source|input|output|payload|provenance|producer|generation|control|sha256|file|artifact|baseline',re.I)
    for frozen in scope['records']:
        p=Path(frozen['path']);meta=frozen['identity'];before=p.stat()
        assert before.st_size==meta['bytes'] and sha(p)==meta['sha256']
        header={};keys=collections.Counter();types=collections.Counter();refs=collections.Counter();examples={};feature_count=0
        def visit(v,path,parent=None):
            nonlocal reference_count
            if isinstance(v,dict):
                for k,x in v.items():keys[k]+=1;visit(x,path+'/'+k,v)
            elif isinstance(v,list):
                for x in v:visit(x,path+'/[]',parent)
            elif isinstance(v,str):
                types['string']+=1
                key=path.rsplit('/',1)[-1]
                if relevant.search(key) or ext.search(v):
                    signature=(path,v);refs[signature]+=1
                    if len(refs)>100000:raise ValueError('Explicit metadata reference count bound')
                # Exact typed path only, never a basename/generation-name join.
                if (ext.search(v) or '/' in v or '\\\\' in v) and not v.startswith(('http:','https:')):
                    candidates=[norm(v)] if PureWindowsPath(v).is_absolute() else [norm(p.parent/v),norm(ROOT/v)]
                    for candidate in set(candidates)&set(lookup):
                        target=lookup[candidate]
                        role='INPUT_USAGE_OR_REFERENCE_ONLY'
                        if re.search(r'/(?:outputs|output_files|written_files|artifacts)(?:/|$)',path,re.I):role='EXPLICIT_OUTPUT_REFERENCE_NOT_EXECUTION_PROOF'
                        hashes={k:x for k,x in (parent or {}).items() if isinstance(x,str) and re.fullmatch(r'[a-fA-F0-9]{64}',x)}
                        matches.append(dict(dataset=target,metadata=str(p),metadata_sha256=meta['sha256'],schema=header.get('schema'),json_key_path=path,declared_value=v,declared_hash_fields=hashes,relationship=role,payload_rehashed=False))
            elif isinstance(v,(int,float)):types['number']+=1
            elif v is None:types['null']+=1
            else:types['boolean']+=1
        status='PARSED_STRICT_COMPLETE';error=None
        try:
            for key,index,value in Stream(p).items():
                if index is None:
                    if isinstance(value,dict) and '__stream_array_count__' in value:header[key+'_array_count']=value['__stream_array_count__']
                    elif isinstance(value,(str,int,float,bool,type(None))):header[key]=value
                    elif key in ('inputs','window','mean_step_km'):header[key]=value
                if key=='features' and index is not None:feature_count+=1
                visit(value,'/'+key+('/[]' if index is not None else ''))
        except (ValueError,AssertionError,OSError) as e:status='PARSE_OR_ACCESS_FAILURE_PRESERVED';error=repr(e)
        after=p.stat();assert (before.st_size,before.st_mtime_ns)==(after.st_size,after.st_mtime_ns)
        entries=[dict(key_path=k,value=v,count=n) for (k,v),n in refs.items()]
        reference_count+=len(entries)
        doc=dict(path=str(p),metadata_identity=meta,status=status,error=error,header=header,features_streamed=feature_count,member_keys=dict(keys),scalar_types=dict(types),declared_references=entries,geometry_not_interpreted=True)
        with gzip.open(a.out/'CEAROI_PHYS_LOG_oversized-metadata-documents_v2.jsonl.gz','ab',compresslevel=6) as stream:
            stream.write((json.dumps(doc,ensure_ascii=False,separators=(',',':'))+'\n').encode('utf-8'))
        docs.append({k:v for k,v in doc.items() if k!='declared_references'})
        print(json.dumps(dict(file=p.name,status=status,features=feature_count,reference_values=len(entries))),flush=True)
    resolved={(m['dataset']['root'],m['dataset']['path']) for m in matches}
    result=dict(scope_path=str(SCOPE),scope_sha256=sha(SCOPE),documents=10,
        parsed_complete=sum(d['status']=='PARSED_STRICT_COMPLETE' for d in docs),
        preserved_prior_errors=scope['preserved_prior_errors'],declared_reference_values=reference_count,
        strict_unmatched_before=551,documentary_relationships_located=len(resolved),
        strict_remaining=551-len(resolved),matches=matches,
        remaining=[r for r in debt if (r['root'],r['path']) not in resolved],
        input_reference_is_not_writer_proof=True,currentness_not_reclassified=True,
        payloads_read=0,payloads_hashed=0,world_cells_read=0,target_imports=0,target_executions=0)
    (a.out/'CEAROI_PHYS_LOG_oversized-metadata-lineage-result_v1.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')

if __name__=='__main__':dispatch(main)
