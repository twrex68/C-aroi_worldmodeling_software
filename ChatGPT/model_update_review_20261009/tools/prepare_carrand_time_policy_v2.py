"""Record the explicit 1,800-second reply, preserving historical policy bytes."""
import copy
import json
from datetime import datetime, timezone
from prepare_carrand_region143_context_v3 import P, T, read, ref, save


def main():
    prior_path = P+'carrand_northern_execution_policy_v3.json'
    prior = read(prior_path)
    approval = dict(schema='carrand-northern-execution-approval-v4', approved=True,
        author_reply='30 minutes (1,800 seconds)',
        question_item_id='["request_user_input_async","call_2fa5ab099bbd405dbc56912f800e5ff8",0]',
        question='The current limit is 10 minutes (600 seconds) per job. What should the new per-job limit be?',
        recorded_utc=datetime.now(timezone.utc).isoformat(), scope_id=prior['scope_id'],
        previous_scoped_policy=ref(prior_path), approved_limits=dict(prior['limits'], wall_seconds=1800),
        only_changed_limit='wall_seconds: 600 -> 1800', geography_approval=False,
        world_rollout_authorized=False, scope=prior['scope'],
        historical_receipts_and_policies_preserved=True,
        transition='New launcher and profiles resume the exact completed northern checkpoint; no active worker is extended or restarted.')
    approval_path = P+'carrand_northern_execution_approval_v4.json'
    save(approval_path, approval)
    policy = copy.deepcopy(prior)
    policy.update(schema='bounded-host-scoped-policy-v4', approval=ref(approval_path), supersedes=ref(prior_path))
    policy['limits']['wall_seconds'] = 1800
    save(P+'carrand_northern_execution_policy_v4.json', policy)
    print(json.dumps(dict(passed=True, limits=policy['limits'], historical_policy_unchanged=ref(prior_path))))


if __name__ == '__main__': main()
