"""Read the signed, forward district shards inside both released native windows."""
import argparse
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np
from world_model.checkpoint import CheckpointStore
from world_model.harness.order_release import D, REPAIR
from world_model.harness.replay_release import MODEL, REPO, read, require, digest
from world_model.obligations import declared
from world_model.safe_io import write_new_json

def run(root,out):
    prior=MODEL/'evidence/t002s06'
    checkpoint=read(prior/'checkpoint/CHECKPOINT.json')['records']
    result={}
    for case in read(REPAIR/'bind_r2/out/BOUND.json')['cases']:
        box=case['bbox']
        declared.require_inside('lp',box,root=root)
        name=case['folder']
        folder=prior/'clean_r1/out'/name/'forward'
        points={}
        transitions=defaultdict(list)
        counts=Counter()
        signature=read(prior/'clean_r1/out/DISPATCH.json')['cases'][name]['forward']['signature']
        records=CheckpointStore(folder,signature,max_blob_bytes=250000).recover()
        for record in records:
            writer=record['state']['writer']
            payload=folder/record['blob']['path']
            require(digest(payload)==record['blob']['sha256']==checkpoint[payload.relative_to(REPO).as_posix()],'Signed shard changed')
            with np.load(payload,allow_pickle=False) as data:
                for p,q,dst in zip(data['yx'],data['receiver_yx'],data['receiver_district']):
                    p,q=tuple(map(int,p)),tuple(map(int,q))
                    receiver=f'LP-E{dst:03d}' if dst else 'marine'
                    require(p not in points and all(box[0]<=y<box[2] and box[1]<=x<box[3] for y,x in [p,q]),'Duplicate or out of scope')
                    counts[writer]+=1
                    points[p]=(writer,receiver,q)
                    if writer!=receiver:
                        transitions[writer,receiver].append([p,q])
        shore=tuple(case['shore_yx'])
        for start,(owner,receiver,q) in points.items():
            require(points[q][0]==receiver,'Receiver shard owner differs')
        seq=[]
        p=tuple(case['source_yx'])
        seen=set()
        while p not in seen:
            seen.add(p)
            owner,_,q=points[p]
            if not seq or seq[-1]!=owner:
                seq.append(owner)
            if p==shore:break
            p=q
        require(p==shore and seq[-1]=='marine' and len(points)==case['saved_finite'],'Terminal differs')
        result[name]=dict(source_yx=case['source_yx'],shore_yx=case['shore_yx'],source_to_shore=seq,
            writers=dict(counts),tiles=case['tiles'],tile_handoffs=case['saved_seams'],finite=len(points),
            crossings=[dict(donor=a,receiver=b,pairs_yx=sorted(vals)) for (a,b),vals in sorted(transitions.items())],
            journal=folder.relative_to(REPO).as_posix(),signed_commits=len(records))
    write_new_json(out/'STRIPS.json',result)

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    for k in ('root','work','out'):ap.add_argument('--'+k,type=Path,required=True)
    a=ap.parse_args();run(a.root,a.out)
