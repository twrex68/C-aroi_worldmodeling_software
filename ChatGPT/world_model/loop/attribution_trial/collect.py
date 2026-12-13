"""Read only the public final answer and usage from the named trial reviewer sessions."""
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
ROLES = {role + str(n): (role, n) for role in ("eye", "judge") for n in range(1, 5)}


def read(path):
    return json.loads(path.read_bytes())


def write(path, data):
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(data, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8")
    temp.replace(path)


def collect(session_dir, parent_id):
    results = {}
    for path in session_dir.glob("*.jsonl"):
        with path.open(encoding="utf-8") as stream:
            source = json.loads(next(stream))["payload"].get("source")
            if not isinstance(source, dict):
                continue
            spawn = source.get("subagent", {}).get("thread_spawn", {})
            name = spawn.get("agent_path", "").split("/")[-1]
            if name not in ROLES or spawn.get("parent_thread_id") != parent_id:
                continue
            answer = usage = None
            for line in stream:
                if '"type":"task_complete"' not in line and '"type":"token_count"' not in line:
                    continue
                event = json.loads(line)
                payload = event["payload"]
                if payload.get("type") == "task_complete":
                    answer = payload.get("last_agent_message")
                    stamp = event["timestamp"]
                if payload.get("type") == "token_count" and payload.get("info"):
                    usage = payload["info"]["total_token_usage"]
            if answer and usage:
                results[name] = dict(answer=answer, updated=stamp,
                                     tokens=usage["input_tokens"] - usage["cached_input_tokens"] + usage["output_tokens"])
    write(ROOT / "reviewers.json", results)


if __name__ == "__main__":
    collect(Path(sys.argv[1]), sys.argv[2])

