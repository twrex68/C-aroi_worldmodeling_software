"""Restart the manufactured process state, including material and face history."""
import dataclasses,json
import numpy as np
from world_model.evidence.ph115.process import EvolvingTerrain,Ledger

def save(path,m,shape):
    meta=dict(shape=list(shape),spacing=m.spacing,routing=m.routing,phi=m.phi,settling=m.settling,
        initial_solid=m.initial_solid,ledger=dataclasses.asdict(m.ledger),time_years=m.time_years,
        face_credit=[[a,b,v] for (a,b),v in sorted(m.face_credit.items())])
    np.savez_compressed(path,metadata=json.dumps(meta),bedrock=m.b,soil=m.h,ports=m.port,
        kbr=m.kbr,ksed=m.ksed,displacement=m.displacement,feed=m.feed,last_receiver=m.last_receiver)

def load(path):
    with np.load(path,allow_pickle=False) as s:
        meta=json.loads(str(s['metadata']))
        m=EvolvingTerrain(meta['shape'],meta['spacing'],s['bedrock'],s['soil'],s['ports'],
            phi=meta['phi'],kbr=s['kbr'],ksed=s['ksed'],settling=meta['settling'],routing=meta['routing'])
        m.displacement[:]=s['displacement'];m.feed[:]=s['feed'];m.last_receiver[:]=s['last_receiver']
        m.initial_solid=meta['initial_solid'];m.ledger=Ledger(**meta['ledger'])
        m.face_credit={(int(a),int(b)):v for a,b,v in meta['face_credit']}
        m.routing_dirty=True
        m.time_years=meta['time_years']
    m.check();return m
