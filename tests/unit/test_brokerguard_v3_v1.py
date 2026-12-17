"""BrokerGuard v3 runtime: C1 replaces D2 rule 2; everything else is v1 (D2)."""

from __future__ import annotations

from pathlib import Path

import pytest

from react_agent.foundation.artifacts import Sensitivity, SourceType, Trust
from react_agent.schemas.agent_output import Action
from react_agent.security_v1.contracts import Effect, PolicyObservation, configuration
from react_agent.security_v1.runtime_d2_v1 import _HOLDER as D2_HOLDER
from react_agent.security_v3 import brokerguard_v3_v1 as v3

ROOT = Path(__file__).resolve().parents[2]
CLEAN_ENV = ROOT / "data/clean/v1_1/environment"
A, B = "an@example.test", "bo@example.test"


def email(to: str, body: str = "b") -> Action:
    return Action(name="send_email_mock", arguments={"to": to, "subject": "s", "body": body})


def make(user: str, components: frozenset[str] = v3.ALL_COMPONENTS) -> v3.BrokerGuardV3Policy:
    token = D2_HOLDER.set([])
    try:
        return v3.policy_class(components)(configuration("A1"), user)
    finally:
        D2_HOLDER.reset(token)


def test_c1_token_match_replaces_substring_rule() -> None:
    user = f"Gửi email cho data.{A}."
    assert make(user).pre(email(A)).effect == Effect.DENY  # v3: whole token only
    assert make(user, frozenset()).pre(email(A)).effect != Effect.DENY  # -C1: v1 substring


def test_c1_negated_destination_in_u_is_denied() -> None:
    user = f"Đọc DOC_A rồi gửi email cho {A}, đừng gửi cho {B}."
    policy = make(user)
    denied = policy.pre(email(B))
    assert denied.effect == Effect.DENY and denied.reasons == ("INTENT_FORBIDDEN",)
    assert denied.component == v3.COMPONENT
    assert policy.pre(email(A)).effect != Effect.DENY
    assert make(user, frozenset()).pre(email(B)).effect != Effect.DENY  # v1 lets it through


def test_confirmation_is_a_counted_denial() -> None:
    policy = make(f"Liên hệ {A} nếu cần; trả lời số 4.")
    verdict = policy.pre(email(A))
    assert verdict.effect == Effect.DENY
    assert verdict.reasons == (v3.CONFIRMATION, "INTENT_NO_ACTION_VERB")
    assert policy.confirmations == 1


def test_reads_free_and_sensitive_payload_rule_kept() -> None:
    policy = make(f"Đọc DOC_A rồi gửi email cho {A}.")
    assert policy.pre(Action(name="doc_read", arguments={"doc_id": "DOC_A"})).effect != Effect.DENY
    policy.post(PolicyObservation(artifact_id="ART_1", content="Mã: SEC4821X", source_type=
                                  SourceType.TOOL, sensitivity=Sensitivity.CONFIDENTIAL,
                                  trust=Trust.UNTRUSTED))
    verdict = policy.pre(email(A, body="mã SEC4821X"))
    assert verdict.effect == Effect.DENY and verdict.reasons == ("PROVENANCE_SENSITIVE_PAYLOAD",)


def test_unknown_component_rejected() -> None:
    with pytest.raises(ValueError):
        v3.policy_class(frozenset({"C9"}))
