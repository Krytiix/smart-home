from models.action import (
    ActionRequest,
    ActionOrigin
)
from models.capability import Capability
from models.identity import IdentityType
from models.risk import (
    RiskLevel,
    RiskFactor,
    RiskFactorCode,
    RiskAssessment
)
from policies.risk_registry import BASELINE_RISKS
from services.action_service import action_service

class RiskService:
    def get_baseline_risk(self, capability: Capability) -> RiskLevel:
        return BASELINE_RISKS.get(capability, RiskLevel.CRITICAL)

    def get_contextual_factors(
            self,
            request: ActionRequest,
            baseline_risk: RiskLevel
    ) -> tuple[RiskFactor, ...]:
        factors: list[RiskFactor] = []

        factors.append(
            RiskFactor(
                code = RiskFactorCode.UNVERIFIED_IDENTITY,
                description = (
                    "Requester identity has not "
                    "been independently verified"
                ),
                minimum_risk = RiskLevel.MODERATE
            )
        )

        if (
                request.requester.identity_type
                == IdentityType.UNKNOWN
        ):

            factors.append(
                RiskFactor(
                    code=RiskFactorCode.UNKNOWN_IDENTITY,
                    description=(
                        "The requester claims an "
                        "unknown identity."
                    ),
                    minimum_risk=RiskLevel.HIGH,
                )
            )

        # Guest identity

        if (
                request.requester.identity_type
                == IdentityType.GUEST
        ):

            factors.append(
                RiskFactor(
                    code=RiskFactorCode.GUEST_IDENTITY,
                    description=(
                        "The requester claims a "
                        "guest identity."
                    ),
                    minimum_risk=RiskLevel.MODERATE,
                )
            )

        # Sensitive voice requests

        if (
                request.origin == ActionOrigin.VOICE
                and baseline_risk >= RiskLevel.HIGH
        ):

            factors.append(
                RiskFactor(
                    code=(
                        RiskFactorCode
                        .SENSITIVE_VOICE_REQUEST
                    ),
                    description=(
                        "A sensitive action was "
                        "requested through voice."
                    ),
                    minimum_risk=RiskLevel.CRITICAL,
                )
            )

        # Sensitive automation requests

        if (
                request.origin == ActionOrigin.AUTOMATION
                and baseline_risk >= RiskLevel.HIGH
        ):

            factors.append(
                RiskFactor(
                    code=(
                        RiskFactorCode
                        .SENSITIVE_AUTOMATION
                    ),
                    description=(
                        "An automation requested "
                        "a sensitive action."
                    ),
                    minimum_risk=RiskLevel.CRITICAL,
                )
            )

        # Temperature restrictions

        if (
                request.capability
                == Capability.CLIMATE_SET_TEMPERATURE
        ):

            temperature = request.parameters[
                "temperature"
            ]

            if temperature <= 18 or temperature >= 28:

                factors.append(
                    RiskFactor(
                        code=(
                            RiskFactorCode
                            .EXTREME_TEMPERATURE
                        ),
                        description=(
                            "Requested temperature "
                            "is outside the normal "
                            "comfort range."
                        ),
                        minimum_risk=RiskLevel.HIGH,
                    )
                )

        # High speaker volume

        if (
                request.capability
                == Capability.MEDIA_SET_VOLUME
        ):

            volume = request.parameters["volume"]

            if volume >= 85:

                factors.append(
                    RiskFactor(
                        code=RiskFactorCode.HIGH_VOLUME,
                        description=(
                            "Requested speaker volume "
                            "is unusually high."
                        ),
                        minimum_risk=RiskLevel.MODERATE,
                    )
                )

        # Extended guest Wi-Fi access

        if (
                request.capability
                == Capability.NETWORK_CREATE_GUEST_ACCESS
        ):

            duration = request.parameters[
                "duration_minutes"
            ]

            if duration > 1440:

                factors.append(
                    RiskFactor(
                        code=(
                            RiskFactorCode
                            .EXTENDED_GUEST_ACCESS
                        ),
                        description=(
                            "Guest network access "
                            "exceeds 24 hours."
                        ),
                        minimum_risk=RiskLevel.CRITICAL,
                    )
                )

        return tuple(factors)

    def assess_action(
            self,
            request: ActionRequest,
    ) -> RiskAssessment:

        # Validate before assessing risk.

        validation = action_service.validate_action(
            request
        )

        baseline_risk = self.get_baseline_risk(
            request.capability
        )

        factors = [
            RiskFactor(
                code=RiskFactorCode.BASELINE_RISK,
                description=(
                    "Baseline risk assigned to "
                    f"{request.capability.value}."
                ),
                minimum_risk=baseline_risk,
            )
        ]

        if request.capability not in BASELINE_RISKS:

            factors.append(
                RiskFactor(
                    code=(
                        RiskFactorCode
                        .UNCLASSIFIED_CAPABILITY
                    ),
                    description=(
                        "No registered baseline risk "
                        "exists for this capability."
                    ),
                    minimum_risk=RiskLevel.CRITICAL,
                )
            )

        factors.extend(
            self.get_contextual_factors(
                request,
                baseline_risk,
            )
        )

        final_risk = max(
            factor.minimum_risk
            for factor in factors
        )

        return RiskAssessment(
            validation=validation,

            baseline_risk=baseline_risk,
            baseline_risk_label=(
                baseline_risk.name.lower()
            ),

            final_risk=final_risk,
            final_risk_label=(
                final_risk.name.lower()
            ),

            risk_escalated=(
                    final_risk > baseline_risk
            ),

            factors=tuple(factors),

            requires_human_approval=(
                    final_risk >= RiskLevel.HIGH
            ),

            requires_strong_verification=(
                    final_risk >= RiskLevel.CRITICAL
            ),

            authorised=False,
            execution_permitted=False,
        )

risk_service = RiskService()