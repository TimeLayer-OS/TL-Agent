"""Build and inspect offline TL-Agent workflow drafts. Actions never run."""
# Copyright 2026 TimeLayer
# SPDX-License-Identifier: Apache-2.0
# Modified from TL-Agent's types.rs and validate_bundle.py. This Python edition
# constructs local drafts only. Execution stays disabled. Optional evidence is checked externally.

import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
import tl_network


def require(condition, message):
    if not condition:
        raise ValueError(message)


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "duplicate JSON key")
        result[key] = value
    return result


def fields(obj, *names):
    require(isinstance(obj, dict) and obj.keys() == set(names),
            "expected exactly these fields: " + ", ".join(names))


def identifier(value):
    require(isinstance(value, str) and re.fullmatch(r"[a-z][a-z0-9_]{0,63}", value),
            "use an identifier matching [a-z][a-z0-9_]{0,63}")
    return value


def build(spec):
    fields(spec, "topology_id", "steps")
    name = identifier(spec["topology_id"])
    steps = spec["steps"]
    require(isinstance(steps, list) and steps, "steps must be a nonempty array")

    nodes, edges, positions = [], [], {}
    for i, step in enumerate(steps):
        fields(step, "id", "label", "next")
        action = identifier(step["id"])
        require(action not in positions, f"duplicate step: {action}")
        label = step["label"]
        require(isinstance(label, str) and label.strip() and label.isprintable(),
                f"expected a printable label for {action}")
        positions[action] = i
        nodes.append({"action_id": action, "label": label})

    # With forward edges only, every step after the entry needs an incoming edge.
    reachable = {steps[0]["id"]}
    for step in steps:
        action = step["id"]
        require(action in reachable, f"unreachable step: {action}")
        require(isinstance(step["next"], list), f"expected a next array for {action}")
        seen = set()
        for target in step["next"]:
            identifier(target)
            require(target in positions, f"unknown target: {target}")
            require(positions[target] > positions[action], f"expected a later step: {target}")
            require(target not in seen, f"duplicate edge: {action} -> {target}")
            seen.add(target)
            reachable.add(target)
            edges.append({"from": action, "to": target, "condition": "manual_review"})

    return {
        "format": "tl-agent/local-draft-1",
        "execution": "STOP",
        "manifest": {
            "topology_id": name,
            "actions": list(positions),
            "receipt_count": 0,
            "agent_can_write": False,
            "agent_can_issue_receipts": False,
            "no_receipt_no_action": True,
        },
        "topology": {
            "topology_id": name,
            "entry_action": steps[0]["id"],
            "nodes": nodes,
            "edges": edges,
        },
        "agent_policy": {
            "agent_can_issue_receipts": False,
            "agent_can_modify_receipts": False,
            "agent_can_modify_topology": False,
            "agent_can_request_next_receipt": False,
            "agent_can_execute_without_receipt": False,
            "agent_must_stop_on_missing_context": True,
            "agent_must_report_invalid_receipt": True,
            "text_is_not_proof": True,
        },
        "stop_policy": {
            "stop_on_missing_receipt": True,
            "stop_on_invalid_receipt": True,
            "stop_on_invalid_tlsig": True,
            "stop_on_scope_mismatch": True,
            "stop_on_context_uncertainty": True,
            "stop_on_topology_conflict": True,
            "stop_on_revoked_receipt": True,
            "stop_on_expired_receipt": True,
            "require_user_review_after_stop": True,
        },
    }


def inspect_draft(draft, args=None, raw=None):
    """Rebuild the draft to check internal consistency, not authenticity."""
    topology = draft["topology"]
    steps = {}
    for node in topology["nodes"]:
        action = identifier(node["action_id"])
        steps[action] = {"id": action, "label": node["label"], "next": []}
    for edge in topology["edges"]:
        steps[edge["from"]]["next"].append(edge["to"])
    expected = build({"topology_id": topology["topology_id"], "steps": list(steps.values())})
    # Compare JSON types strictly, including false vs 0.
    require(json.dumps(draft, sort_keys=True) == json.dumps(expected, sort_keys=True),
            "inconsistent draft, rebuild from the source plan")
    if args is not None:
        tl_network.confirm(args, raw, sha256(raw).hexdigest())
    print(f'{topology["topology_id"]} | {len(steps)} steps | {len(topology["edges"])} edges')
    for step in steps.values():
        targets = ", ".join(step["next"]) or "(end)"
        print(f'{step["id"]} -> {targets}  [{step["label"]}]')
    print("Execution: STOP (draft only, no action rights)")


def show_status(store, request_id, expected_digest):
    result = dict(outcome="UNKNOWN", effects=None, retry=False,
                  receipt="UNCONFIRMED", request=None, commit=None)
    if request_id and re.fullmatch(r"[0-9a-f]{32}", request_id):
        result["request"] = request_id
        try:
            from action_status import lookup
            record = lookup(Path(store), request_id, expected_digest)
            if record is not None:
                result.update(outcome=record["status"], effects=record["effects"],
                              commit=record["commit_id"])
        except Exception:
            # A failed lookup cannot establish whether the action took effect.
            pass
    print(json.dumps(result))
    return {"APPLIED": 0, "DECLINED": 3, "UNKNOWN": 4}[result["outcome"]]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    create = commands.add_parser("build", help="write a new draft")
    create.add_argument("plan", type=Path)
    create.add_argument("output", type=Path)
    show = commands.add_parser("inspect", help="check and print a draft")
    show.add_argument("plan", type=Path, metavar="draft")
    tl_network.bind(show)
    status = commands.add_parser("status", help="read a saved receiver decision")
    status.add_argument("store", metavar="STORE")
    status.add_argument("request_id", metavar="REQUEST_ID")
    status.add_argument("expected_digest", metavar="EXPECTED_SHA256")
    if sys.argv[1:2] == ["status"] and sys.argv[2:] not in (["-h"], ["--help"]):
        # Keep malformed status invocations on the same JSON error path.
        if len(sys.argv) != 5 or any(arg.startswith("-") for arg in sys.argv[2:]):
            sys.exit(show_status(None, sys.argv[3] if len(sys.argv) > 3 else None, None))
    args = parser.parse_args()
    if args.command == "status":
        sys.exit(show_status(args.store, args.request_id, args.expected_digest))
    verify = args.command == "inspect" and tl_network.enabled(show, args)
    try:
        raw = args.plan.read_bytes()
        data = json.loads(raw.decode("utf-8"), object_pairs_hook=unique_object)
        if args.command == "build":
            draft = build(data)
            text = json.dumps(draft, ensure_ascii=False, indent=2) + "\n"
            with args.output.open("x", encoding="utf-8", newline="\n") as out:
                out.write(text)
            print("Created draft. Execution: STOP (draft only, no action rights)")
        else:
            inspect_draft(data, args if verify else None, raw)
    except FileExistsError:
        sys.exit("STOP: output already exists, choose a new file")
    except (OSError, ValueError) as err:
        sys.exit(f"STOP: {err}")
    except (KeyError, TypeError, RecursionError):
        sys.exit("STOP: invalid draft structure")


if __name__ == "__main__":
    main()
