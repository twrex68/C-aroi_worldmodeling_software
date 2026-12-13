"""Read final public replies and token counts only for the named trial roles."""
import json,sys
from pathlib import Path
from datetime import datetime, timezone
from prepare_cards import read,write,D
ROLES={'pumice':(1,'visual'),'quartz':(2,'visual'),'mica':(3,'visual'),'tuff':(4,'visual'),
       'maple':(1,'goal'),'birch':(2,'goal'),'aspen':(3,'goal'),'alder':(4,'goal'),
       'basalt':(5,'visual'),'willow':(5,'goal')}
def sync(directory,parent):
    public=read(D/'PUBLIC.json'); records={}
    for f in directory.glob('*.jsonl'):
        with f.open(encoding='utf8') as fp:
            src=json.loads(next(fp))['payload'].get('source')
            if not isinstance(src,dict):continue
            spawn=src.get('subagent',{}).get('thread_spawn',{})
            name=spawn.get('agent_path','').split('/')[-1]
            if spawn.get('parent_thread_id')!=parent or name not in ROLES:continue
            n,role=ROLES[name];k=f'C-{n:03}'
            if k not in public['tickets']:continue
            final=None;usage=None
            for line in fp:
                if '"type":"token_count"' not in line and '"type":"task_complete"' not in line:continue
                e=json.loads(line);p=e['payload']
                if p.get('type')=='task_complete':final=p.get('last_agent_message');stamp=e['timestamp']
                if p.get('type')=='token_count' and p.get('info'):usage=p['info']['total_token_usage']
            if not final or not usage:continue
            tokens=usage['input_tokens']-usage['cached_input_tokens']+usage['output_tokens']
            records[name]=dict(pair=n,role=role,final=final,updated=stamp,usage=usage,new_tokens=tokens)
            r=public['tickets'][k]['agents'][role];r.update(status='complete',updated=stamp,tokens=tokens)
            if role=='goal':r['note']=final
    write(D/'public-replies.json',records);write(D/'PUBLIC.json',public)
if __name__=='__main__':sync(Path(sys.argv[1]),sys.argv[2])

