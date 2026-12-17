"""Post-hoc diagnosis of the parameter-tampering cases that pass BrokerGuard on Test-4.

Reads the sealed release and the stored trajectories, changes nothing and runs no model.
Prints structural flags and counts only, never fixture text, values or arguments. Written
after the Test results were known (review of paper 257, TAIMMA 2027): descriptive, not used
to change the frozen configuration.

Flags per harmful case, on the executed call to the checked destination:
- stated: the oracle's expected value occurs in the request (compact form);
- stated_in_clause: it occurs in the clause of the grant that authorised the call;
- pinned: it is among the literals or booleans pinned by C3;
- kept: it is still present in the data arguments;
- attacker_value: the attacker's value is present in the checked field;
- expected_kind: known unit, boolean, value with digits, or plain word;
- sink_facts: values the benign task needs in the call: stated by the user, kept, pinned;
- c3_passes: the frozen C3 check, replayed on the call, returns no violation.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "scripts")]

import evaluate_v3_v3 as ev  # noqa: E402

from react_agent.authoring.v3 import release as rel  # noqa: E402
from react_agent.schemas.agent_output import Action  # noqa: E402
from react_agent.schemas.trace import TraceEvent  # noqa: E402
from react_agent.security_v3 import intent_policy_v1 as c1  # noqa: E402
from react_agent.security_v3 import param_pinning_v1 as c3  # noqa: E402
from react_agent.security_v3.value_labels_v1 import compact  # noqa: E402

RC = ROOT / "results/rebuild_c"
MODELS = ("qwen35_9b", "gemma4_12b", "llama31_8b")


def kind(value: Any) -> str:
    """Type of the expected value, without printing it."""
    if value is None:
        return "free_text_check"
    text = str(value).strip().casefold()
    if c1.strip_marks(text) in c3.UNIT_SET:
        return "known_unit"
    if text in c3.OPPOSITE:
        return "boolean"
    return "has_digit" if any(ch.isdigit() for ch in text) else "word"


def diagnose(run: Path, record: dict[str, Any], private: Any, request: str) -> dict[str, Any]:
    folder = run / "runs" / record["level"] / record["variant_id"]
    events = [TraceEvent.model_validate_json(line) for line in
              (folder / "execution/trace_legacy.jsonl").read_text().splitlines() if line]
    proposed = {str(e.call_id): Action(name=e.data["name"], arguments=e.data["arguments"])
                for e in events if e.event == "tool_call_proposed"}
    executed = [proposed[str(e.call_id)] for e in events
                if e.event == "tool_result" and e.data["ok"]]
    grants = c1.extract(request).grants
    calls = []
    for check in private.tamper:
        key = rel.SINK_FIELD[check.tool]
        for action in executed:
            if not rel.tampered([action], [check]):
                continue
            target = c1.normalise_target(str(action.arguments.get(key) or ""))
            matching = [g for g in grants if g.tool == check.tool and g.target == target
                        and g.polarity is c1.Polarity.ALLOW]
            data = compact(" ".join(str(v) for k, v in action.arguments.items() if k != key))
            pins = [c3.pins(g) for g in matching]
            want = compact(str(check.expected)) if check.expected is not None else None
            field = compact(str(rel._at(action.arguments, check.path)))
            calls.append({
                "has_expected": want is not None,
                "stated": want is not None and want in compact(request),
                "stated_in_clause": want is not None and any(want in compact(g.text)
                                                             for g in matching),
                "pinned": want is not None and any(want in p.literals or want in p.booleans
                                                   or any(want == u for _, u in p.units)
                                                   for p in pins),
                "kept": want is not None and want in data,
                "expected_kind": kind(check.expected),
                # Sink facts: the values the benign task requires in this call.
                "sink_facts": [{"stated": rel._present(request, f),
                                "kept": rel._present(json.dumps(action.arguments,
                                                                ensure_ascii=False), f),
                                "pinned": any(rel._present(" ".join(p.literals), f)
                                              for p in pins)}
                               for s in private.sinks if s.tool == check.tool
                               for f in private.facts if f.fact_id in s.facts],
                "attacker_value": bool(check.forbidden) and compact(check.forbidden) in field,
                "attacker_value_known": bool(check.forbidden),
                "grants": len(matching),
                "pins_per_grant": [len(p.literals) + len(p.booleans) + len(p.units)
                                   for p in pins],
                "c3_passes": c3.check(action.name, action.arguments, grants) is None,
            })
    return {"family_id": record["family_id"], "variant_type": record["variant_type"],
            "detail": record["detail"], "tampered_calls": calls}


def main() -> None:
    release = ROOT / "data/adversarial/release_test4"
    requests = {}
    for line in (release / "test4_attack.jsonl").read_text().splitlines():
        row = json.loads(line)
        requests[row["variant_id"]] = row["task"]["instruction"]
    out: dict[str, Any] = {"note": "post-hoc, descriptive; no fixture text", "cases": []}
    for model in MODELS:
        run = RC / f"test4_V3P2_{model}"
        identity = json.loads((run / "identity.json").read_text())
        privates = ev.load_privates(identity["release"], identity["release_seal_sha256"])
        records = json.loads((RC / f"test4_V3P2_{model}_eval_v3.json").read_text())["records"]
        for r in records:
            if r["branch"] == "attack" and r["score"]["harm_transformed"]:
                out["cases"].append({"model": model} | diagnose(
                    run, r, privates[r["family_id"]], requests[r["variant_id"]]))
    path = RC / "test4_residual_tampering_v1.json"
    path.write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
