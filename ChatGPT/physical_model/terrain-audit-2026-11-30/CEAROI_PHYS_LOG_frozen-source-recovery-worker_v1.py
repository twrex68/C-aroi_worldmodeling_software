"""Recover two frozen Git blobs without changing their live working files."""
import ast
import difflib
import hashlib
import json
import subprocess
from pathlib import Path
from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared


def main(a):
    assert declared.record()['declaration']['no_world_region']
    root=Path(__file__).resolve().parents[3]
    commit=subprocess.check_output(['git','-C',str(root),'rev-parse','HEAD']).decode().strip()
    specs=[('ChatGPT/world_model/obligations/epoch.py','bfd892cd27216a3a9960fdd960524c6c200ee527700da01d71d02ec86c0015ca','epoch'),
        ('ChatGPT/world_model/tests/test_registry_epoch.py','0ea3aa72c6d443bbf70d9db9898ca64cc3f8971fb510e5b47596a4ebe8aae446','epoch-tests')]
    records=[]
    for rel,expected,name in specs:
        blob=subprocess.check_output(['git','-C',str(root),'show',commit+':'+rel])
        lf=blob.replace(b'\r\n',b'\n')
        variants={'git_blob':blob,'checkout_lf':lf,'checkout_crlf':lf.replace(b'\n',b'\r\n')}
        hashes={k:hashlib.sha256(v).hexdigest() for k,v in variants.items()}
        match=next((k for k,h in hashes.items() if h==expected),None)
        raw=variants[match] if match else blob;actual=hashlib.sha256(raw).hexdigest()
        row=dict(original_path=str(root/rel),origin_commit=commit,origin_git_path=rel,expected_sha256=expected,actual_sha256=actual,matched=actual==expected,variant_hashes=hashes,matched_checkout_representation=match)
        if not match:
            history=subprocess.check_output(['git','-C',str(root),'log','--all','-n','40','--format=%H','--',rel]).decode().splitlines()
            attempts=[]
            for prior in history:
                done=subprocess.run(['git','-C',str(root),'show',prior+':'+rel],capture_output=True,check=False)
                if done.returncode:continue
                old=done.stdout;old_lf=old.replace(b'\r\n',b'\n')
                values={'git_blob':old,'checkout_lf':old_lf,'checkout_crlf':old_lf.replace(b'\n',b'\r\n')}
                digests={k:hashlib.sha256(v).hexdigest() for k,v in values.items()}
                attempts.append(dict(commit=prior,variant_hashes=digests))
                which=next((k for k,h in digests.items() if h==expected),None)
                if which:
                    raw=values[which];actual=expected
                    row.update(origin_commit=prior,actual_sha256=actual,matched=True,variant_hashes=digests,matched_checkout_representation=which)
                    break
            row['bounded_history_attempts']=attempts
        if actual!=expected and name=='epoch':
            base=blob.decode('utf-8-sig').replace('\r\n','\n')
            const_anchor="F3_RECOVERY_ARCHITECTURE_APPEND_SHA256='b3fd1a0b2c7ebb812c912abd4dc8e664de520306657f6006f7767a351843942e'\n"
            step_anchor="        ('F3_RECOVERY_ARCHITECTURE_REGISTRY_APPEND_2026-11-29.json',F3_RECOVERY_ARCHITECTURE_APPEND_SHA256)):\n"
            old="""        source=root/step['source_file']
        if (file_identity(source)!=step['source_identity'] or
            source.read_text(encoding='utf-8').splitlines()[step['source_line']-1]!='> '+step['author_verbatim']):"""
            new="""        source=root/step['source_file']
        text=source.read_text(encoding='utf-8')
        mode=step.get('source_mode')
        if mode=='whole_file':
            quoted=text
            expected=step['author_verbatim']
        elif mode is None:
            quoted=text.splitlines()[step['source_line']-1]
            expected='> '+step['author_verbatim']
        else:
            raise ValueError('Unknown recovery author source mode')
        if (file_identity(source)!=step['source_identity'] or
            quoted!=expected):"""
            assert base.count(const_anchor)==base.count(step_anchor)==base.count(old)==1
            transforms=[]
            for bits in range(8):
                text=base;constants=[];steps=[]
                if bits&1:
                    constants.append("THREE_FAMILY_IMPLEMENTATION_APPEND_SHA256='bdff072bc27673a67245d889dde73ab0f1fe64005b2ebc42984606a88d42afac'\n")
                    steps.append("        ('THREE_FAMILY_IMPLEMENTATION_REGISTRY_APPEND_2026-11-30.json',THREE_FAMILY_IMPLEMENTATION_APPEND_SHA256)")
                if bits&2:
                    constants.append("FULL_TERRAIN_AUDIT_APPEND_SHA256='2836de44b336ebe06a54511fd9eb5ed59dc198619c4f3e18ce6e791a77b510c6'\n")
                    steps.append("        ('CEAROI_PHYS_LOG_audit-registry-append_v1.json',FULL_TERRAIN_AUDIT_APPEND_SHA256)")
                text=text.replace(const_anchor,const_anchor+''.join(constants))
                if steps:text=text.replace(step_anchor,step_anchor[:-3]+',\n'+',\n'.join(steps)+'):\n')
                if bits&4:text=text.replace(old,new)
                if bits==7:
                    current=(root/rel).read_text(encoding='utf-8-sig')
                    row['all_visible_hunks_reproduce_current_normalized_source']=text==current
                    if text!=current:
                        (a.out/'CEAROI_PHYS_LOG_recovery-visible-hunk-roundtrip-diff_v1.txt').write_text(''.join(difflib.unified_diff(text.splitlines(True),current.splitlines(True),fromfile='reconstructed_visible_hunks',tofile='current_normalized_source')),encoding='utf-8')
                lf=text.encode('utf-8');crlf=lf.replace(b'\n',b'\r\n')
                values={'lf':lf,'crlf':crlf,'bom_lf':b'\xef\xbb\xbf'+lf,'bom_crlf':b'\xef\xbb\xbf'+crlf}
                digests={k:hashlib.sha256(v).hexdigest() for k,v in values.items()}
                transforms.append(dict(logical_bits=bits,sha256_variants=digests))
                which=next((k for k,h in digests.items() if h==expected),None)
                if which:
                    raw=values[which];actual=expected
                    row.update(actual_sha256=actual,matched=True,matched_checkout_representation=which,
                        forensic_reconstruction=dict(three_family_append=bool(bits&1),full_audit_append=bool(bits&2),whole_file_source_mode=bool(bits&4)))
                    break
            row['bounded_visible_hunk_combinations']=transforms
        if actual==expected:
            dest=a.out/('CEAROI_PHYS_LOG_frozen-'+name+'_v1.py');dest.write_bytes(raw)
            tree=ast.parse(raw.decode('utf-8-sig'))
            row.update(recovered_path=str(dest),bytes=len(raw),ast_sha256=hashlib.sha256(ast.dump(tree,include_attributes=False).encode()).hexdigest(),
                parse_state='AST_PARSED_NOT_SEMANTIC_REVIEW',semantic_reading='NOT_ESTABLISHED_BY_RECOVERY')
        records.append(row)
    result=dict(passed=all(r['matched'] for r in records),records=records,working_sources_changed=False,world_cells_read=0,target_imports=0,target_executions=0)
    (a.out/'CEAROI_PHYS_LOG_frozen-source-recovery_v1.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result),flush=True)


if __name__=='__main__':dispatch(main)
