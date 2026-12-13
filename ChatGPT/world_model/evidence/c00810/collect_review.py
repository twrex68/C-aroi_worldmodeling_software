"""Read the final replies and measured usage of only the three C-008 review roles."""
import json
import sys
from pathlib import Path

def collect(directory, parent_id, role):
    for path in directory.glob("*.jsonl"):
        with path.open(encoding="utf8") as stream:
            source = json.loads(next(stream))["payload"].get("source")
            if not isinstance(source, dict):
                continue
            spawn = source.get("subagent", {}).get("thread_spawn", {})
            if spawn.get("agent_path") != "/root/" + role or spawn.get("parent_thread_id") != parent_id:
                continue
            usage = answer = None
            for line in stream:
                if '"type":"token_count"' not in line and '"type":"task_complete"' not in line:
                    continue
                event=json.loads(line)
                payload=event["payload"]
                if payload.get("type")=="task_complete":
                    answer=payload.get("last_agent_message")
                    stamp=event["timestamp"]
                if payload.get("type")=="token_count" and payload.get("info"):
                    usage=payload["info"]["total_token_usage"]
            if usage and answer:
                tokens=usage['input_tokens']-usage['cached_input_tokens']+usage['output_tokens']
                return dict(answer=answer, tokens=tokens, updated=stamp)
    raise RuntimeError("Reviewer result is not available.")

if __name__=="__main__":
    directory,parent,role=sys.argv[1:]
    if role not in ("c8eye","c8numbers","c8goal"):
        raise ValueError("Unexpected reviewer")
    result=collect(Path(directory),parent,role)
    out=Path(__file__).resolve().parent/"reviews"
    out.mkdir(exist_ok=True)
    (out/(role+".json")).write_text(json.dumps(result,indent=2)+"\n",encoding="utf8")
    print(role,result["tokens"])

