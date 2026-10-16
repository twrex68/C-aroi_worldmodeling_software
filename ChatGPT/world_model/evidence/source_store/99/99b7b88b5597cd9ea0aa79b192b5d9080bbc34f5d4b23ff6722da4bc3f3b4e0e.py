"""Load complete original pass records in global order for a containing frame."""
import copy
import numpy as np
from launch_carrand_scoped_worker_v5 import bound


def restore_metadata(metadata):
    row=copy.deepcopy(metadata)
    if 'pocket_classes' in row:row['pocket_classes']={int(k):v for k,v in row['pocket_classes'].items()}
    return row


def records(doc,frame=(0,7572,0,8192)):
    """Preserve relative near indices; only bs changes with the outer frame."""
    assert doc['passed']
    assert len(frame)==4 and frame[0]<frame[1] and frame[2]<frame[3]
    result=[]
    with np.load(bound(doc['payload']),allow_pickle=False) as arrays:
        for entry in doc['records']:
            row=restore_metadata(entry['metadata']);b=row['bbox']
            assert frame[0]<=b[0]<b[1]<=frame[1] and frame[2]<=b[2]<b[3]<=frame[3],(entry['global_label'],frame)
            for key,names in entry['fields'].items():
                row[key]=[arrays[name] for name in names] if isinstance(names,list) else arrays[names]
            row['id']=entry['global_label']
            row['bs']=(slice(b[0]-frame[0],b[1]-frame[0]),slice(b[2]-frame[2],b[3]-frame[2]))
            result.append(row)
    assert [r['id'] for r in result]==sorted(r['id'] for r in result)
    return result
