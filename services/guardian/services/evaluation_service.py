import logging
from datetime import datetime, timezone
from uuid import uuid4
from models.action import ActionRequest
from models.identity import IdentityType
from models.policy import PolicyEffect
from models.decision import (
    DecisionEffect,
    DecisionReasonCode,
    PolicyFinding,
    PolicyDecision
)
from models.risk import (
    RiskAssessment,
    RiskFactorCode
)
from policies.permission_registry import (
    CAPABILITY_PERMISSIONS,
    PERMISSION_REGISTRY_VERSION
)
from services.policy_service import policy_service
from services.risk_service import risk_service

logger = logging.getLogger(__name__)

class EvaluationService:
    @staticmethod
    def resolve_decision(
            findings: tuple[PolicyFinding, ...],
    ) -> DecisionEffect:
        effects = {
            finding.effect
            for finding in findings
        }

        if DecisionEffect.DENY in effects:
            return DecisionEffect.DENY

        if DecisionEffect.ALLOW not in effects:
            return DecisionEffect.DENY

        if DecisionEffect.REQUIRE_APPROVAL in effects:
            return DecisionEffect.REQUIRE_APPROVAL

        return DecisionEffect.ALLOW

    def evaluate_constitution(self) -> tuple[PolicyFinding, ...]:
        constitution = (
            policy_service.get_constitution()
        )

        required_policies = {
            "EST-003",
            "EST-004",
            "EST-005",
            "EST-006",
            "EST-007",
            "EST-022",
            "EST-023",
            "EST-025",
            "EST-028"
        }

        mandatory_policies = {
            policy.id
            for policy in constitution.policies
            if policy.mandatory
        }

        if (
            constitution.default_effect
            != PolicyEffect.DENY
            or not required_policies.issubset(
                mandatory_policies
            )
        ):
            return (
                PolicyFinding(
                    code = DecisionReasonCode.CONSTITUTION_UNAVAILABLE,
                    effect = DecisionEffect.DENY,
                    description = (
                        "Required constitutional "
                        "security policies are missing "
                        "or invalid."
                    ),
                    policy_ids = (
                        "EST-028",
                    ),
                )
            )
        return ()

    def evaluate_identity(
        self,
            request: ActionRequest,
            risk: RiskAssessment
    ) -> tuple[PolicyFinding, ...]:
        findings: list[PolicyFinding] = []

        if not risk.validation.requester_verified:
            findings.append(
                PolicyFinding(
                    code = DecisionReasonCode.IDENTITY_NOT_VERIFIED,
                    effect = DecisionEffect.DENY,
                    description = (
                        "Requester identity has not "
                        "been independently verified."
                    ),
                    policy_ids = (
                        "EST-005",
                        "EST-025"
                    )
                )
            )

        if (
                request.requester.identity_type
                == IdentityType.UNKNOWN
        ):

            findings.append(
                PolicyFinding(
                    code=(
                        DecisionReasonCode
                        .UNKNOWN_IDENTITY
                    ),
                    effect=DecisionEffect.DENY,
                    description=(
                        "Unknown identities cannot "
                        "receive device permissions."
                    ),
                    policy_ids=("EST-003",),
                )
            )

        return tuple(findings)

    def evaluate_capability(
        self,
        request: ActionRequest
    ) -> tuple[PolicyFinding, ...]:
        rule = CAPABILITY_PERMISSIONS.get(request.capability)

        if rule is None:
            return (
                PolicyFinding(
                    code = DecisionReasonCode.CAPABILITY_NOT_REGISTERED,
                    effect = DecisionEffect.DENY,
                    description = (
                        "No permission policy exists "
                        "for the requested capability."
                    ),
                    policy_ids = (
                        "EST-003",
                        "EST-004"
                    ),
                ),
            )

        findings: list[PolicyFinding] = []

        if (
            request.requester.identity_type
            not in rule.allowed_identity_types
        ):
            findings.append(
                PolicyFinding(
                    code = DecisionReasonCode.IDENTITY_TYPE_NOT_PERMITTED,
                    effect = DecisionEffect.DENY,
                    description = (
                        "The claimed identity type "
                        "is not eligible to use "
                        "this capability"
                    ),
                    policy_ids = (
                        "EST-005",
                    )
                )
            )

        if request.origin not in rule.allowed_origins:
            findings.append(
                PolicyFinding(
                    code = DecisionReasonCode.ORIGIN_NOT_PERMITTED,
                    effect = DecisionEffect.DENY,
                    description = (
                        "The claimed request origin "
                        "is not permitted for "
                        "this capability."
                    ),
                    policy_ids = (
                        "EST-005",
                    )
                )
            )

        if findings:
            return tuple(findings)

        findings.append(
            PolicyFinding(
                code=(
                    DecisionReasonCode
                    .PERMISSION_NOT_VERIFIED
                ),
                effect=DecisionEffect.DENY,
                description=(
                    "Capability eligibility matched, "
                    "but no verified permission grant "
                    "has been established."
                ),
                policy_ids=("EST-005",),
            )
        )

        return tuple(findings)

    def evaluate_target(
            self,
            request: ActionRequest,
    ) -> tuple[PolicyFinding, ...]:

        return (
            PolicyFinding(
                code=(
                    DecisionReasonCode
                    .TARGET_NOT_VERIFIED
                ),
                effect=DecisionEffect.DENY,
                description=(
                    "The requested device has not "
                    "been independently verified "
                    "against a trusted target registry."
                ),
                policy_ids=("EST-005",),
            ),
        )

    def evaluate_risk(
            self,
            request: ActionRequest,
            risk: RiskAssessment,
    ) -> tuple[PolicyFinding, ...]:

        findings: list[PolicyFinding] = []

        rule = CAPABILITY_PERMISSIONS.get(
            request.capability
        )

        if any(
                factor.code
                == RiskFactorCode.UNCLASSIFIED_CAPABILITY
                for factor in risk.factors
        ):

            findings.append(
                PolicyFinding(
                    code=(
                        DecisionReasonCode
                        .UNCLASSIFIED_CAPABILITY
                    ),
                    effect=DecisionEffect.DENY,
                    description=(
                        "The capability does not have "
                        "a registered risk classification."
                    ),
                    policy_ids=(
                        "EST-003",
                        "EST-028",
                    ),
                )
            )

        strong_verification = (
                risk.requires_strong_verification
                or (
                        rule is not None
                        and rule.requires_strong_verification
                )
        )

        requires_approval = (
                risk.requires_human_approval
                or strong_verification
                or (
                        rule is not None
                        and rule.requires_human_approval
                )
        )

        if requires_approval:

            findings.append(
                PolicyFinding(
                    code=(
                        DecisionReasonCode
                        .HUMAN_APPROVAL_REQUIRED
                    ),
                    effect=(
                        DecisionEffect.REQUIRE_APPROVAL
                    ),
                    description=(
                        "This action requires verified "
                        "human approval before execution."
                    ),
                )
            )

        if strong_verification:

            findings.append(
                PolicyFinding(
                    code=(
                        DecisionReasonCode
                        .STRONG_VERIFICATION_REQUIRED
                    ),
                    effect=(
                        DecisionEffect.REQUIRE_APPROVAL
                    ),
                    description=(
                        "Additional identity verification "
                        "is required for this action."
                    ),
                )
            )

        return tuple(findings)

    def evaluate_action(
            self,
            request: ActionRequest,
    ) -> PolicyDecision:
        risk = risk_service.assess_action(request)

        constitution_version = "unavailable"
        constitution_hash = "unavailable"

        findings: list[PolicyFinding] = []

        try:

            constitution = (
                policy_service.get_constitution()
            )

            constitution_version = (
                constitution.version
            )

            constitution_hash = (
                policy_service.get_integrity_hash()
            )

            findings.extend(
                self.evaluate_constitution()
            )

            findings.extend(
                self.evaluate_identity(request, risk)
            )

            findings.extend(
                self.evaluate_capability(request)
            )

            findings.extend(
                self.evaluate_target(request)
            )

            findings.extend(
                self.evaluate_risk(request, risk)
            )

            decision = self.resolve_decision(
                tuple(findings)
            )

        except Exception:

            logger.exception(
                "Guardian policy evaluation failed"
            )

            findings.append(
                PolicyFinding(
                    code=(
                        DecisionReasonCode
                        .EVALUATION_FAILURE
                    ),
                    effect=DecisionEffect.DENY,
                    description=(
                        "An internal policy evaluation "
                        "failure prevented authorisation."
                    ),
                    policy_ids=("EST-028",),
                )
            )

            decision = DecisionEffect.DENY

        if (
                decision == DecisionEffect.DENY
                and not any(
            finding.effect == DecisionEffect.DENY
            for finding in findings
        )
        ):

            findings.append(
                PolicyFinding(
                    code=(
                        DecisionReasonCode.DEFAULT_DENY
                    ),
                    effect=DecisionEffect.DENY,
                    description=(
                        "No explicit permission was "
                        "established for this action."
                    ),
                    policy_ids=("EST-003",),
                )
            )

        return PolicyDecision(

            decision_id=uuid4(),

            request_id=risk.validation.request_id,

            correlation_id=(
                risk.validation.correlation_id
            ),

            evaluated_at=datetime.now(timezone.utc),

            constitution_version=constitution_version,

            constitution_hash=constitution_hash,

            permission_registry_version=(
                PERMISSION_REGISTRY_VERSION
            ),

            risk_assessment=risk,

            decision=decision,

            findings=tuple(findings),

            requester_verified=(
                risk.validation.requester_verified
            ),

            requires_human_approval=any(
                finding.effect
                == DecisionEffect.REQUIRE_APPROVAL
                for finding in findings
            ),

            requires_strong_verification=any(
                finding.code
                == (
                    DecisionReasonCode
                    .STRONG_VERIFICATION_REQUIRED
                )
                for finding in findings
            ),

            authorised=False,

            execution_permitted=False,
        )

evaluation_service = EvaluationService()