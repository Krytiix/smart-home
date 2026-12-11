# ESTATE Guardian Policy Evaluation

Version: 1.0.0

## Purpose

Guardian independently evaluates proposed household
actions against deterministic security policies.

## Decision Effects

- ALLOW
- DENY
- REQUIRE_APPROVAL

## Decision Precedence

1. Explicit deny overrides all other findings.
2. Explicit permission must exist.
3. Outstanding approval requirements prevent allowance.
4. Default deny applies when permission is absent.

## Security Requirements

- Requester identities must be independently verified.
- Capability eligibility is not a permission grant.
- Target devices must be independently verified.
- Request origins must be authenticated before being trusted.
- Risk assessments must originate inside Guardian.
- External callers cannot provide security decisions.
- Sensitive actions require verified human approval.
- Internal failures must prevent authorisation.

## Implementation Status

Phase 3.5 implements deterministic policy evaluation
and preliminary capability eligibility policies.

Identity verification, permission grants, trusted
target verification, human approval and execution
remain incomplete.

All external action requests remain denied.

Device execution remains disabled.