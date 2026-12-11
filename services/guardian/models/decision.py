from datetime import datetime
from enum import Enum
from uuid import UUID
from pydantic import BaseModel, ConfigDict
from models.risk import RiskAssessment

class DecisionEffect(str, Enum):
    ALLOW = "allow"
    DENY = "deny"
    REQUIRE_APPROVAL = "require_approval"

class DecisionReasonCode(str, Enum):
    DEFAULT_DENY = "default_deny"
    IDENTITY_NOT_VERIFIED = "identity_not_verified"
    UNKNOWN_IDENTITY = "unknown_identity"
    CAPABILITY_NOT_REGISTERED = "capability_not_registered"
    IDENTITY_TYPE_NOT_PERMITTED = "identity_type_not_permitted"
    PERMISSION_NOT_VERIFIED = "permission_not_verified"
    TARGET_NOT_VERIFIED = "target_not_verified"
    ORIGIN_NOT_PERMITTED = "origin_not_permitted"
    HUMAN_APPROVAL_REQUIRED = "human_approval_required"
    STRONG_VERIFICATION_REQUIRED = "strong_verification_required"
    CAPABILITY_POLICY_MATCHED = "capability_policy_matched"
    CONSTITUTION_UNAVAILABLE = "constitution_unavailable"
    UNCLASSIFIED_CAPABILITY = "unclassified_capability"
    EVALUATION_FAILURE = "evaluation_failure"

class PolicyFinding(BaseModel):
    model_config = ConfigDict(
        frozen = True,
        extra = "forbid"
    )

    code: DecisionReasonCode
    effect: DecisionEffect
    description: str
    policy_ids: tuple[str, ...] = ()

class PolicyDecision(BaseModel):
    model_config = ConfigDict(
        frozen = True,
        extra = "forbid"
    )

    decision_id: UUID
    request_id: UUID
    correlation_id: UUID
    evaluated_at: datetime
    constitution_version: str
    constitution_hash: str
    permission_registry_version: str
    risk_assessment: RiskAssessment
    decision: DecisionEffect
    findings: tuple[PolicyFinding, ...]
    requester_verified: bool = False
    requires_human_approval: bool
    requires_strong_verification: bool
    authorised: bool = False
    execution_permitted: bool = False