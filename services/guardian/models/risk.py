from enum import IntEnum, Enum
from pydantic import BaseModel, ConfigDict
from models.action import ActionValidationResult

class RiskLevel(IntEnum):
    INFORMATIONAL = 0
    LOW = 1
    MODERATE = 2
    HIGH = 3
    CRITICAL = 4

class RiskFactorCode(str, Enum):
    BASELINE_RISK = "baseline_risk"
    UNVERIFIED_IDENTITY = "unverified_identity"
    UNKNOWN_IDENTITY = "unknown_identity"
    GUEST_IDENTITY = "guest_identity"
    SENSITIVE_VOICE_REQUEST = "sensitive_voice_request"
    SENSITIVE_AUTOMATION = "sensitive_automation"
    EXTREME_TEMPERATURE = "extreme_temperature"
    HIGH_VOLUME = "high_volume"
    EXTENDED_GUEST_ACCESS = "extended_guest_access"
    UNCLASSIFIED_CAPABILITY = "unclassified_capability"

class RiskFactor(BaseModel):
    model_config = ConfigDict(
        frozen = True,
        extra = "forbid"
    )

    code: RiskFactorCode
    description: str
    minimum_risk: RiskLevel

class RiskAssessment(BaseModel):
    model_config = ConfigDict(
        frozen = True,
        extra = "forbid"
    )

    validation: ActionValidationResult
    baseline_risk: RiskLevel
    baseline_risk_label: str
    final_risk: RiskLevel
    final_risk_label: str
    risk_escalated: bool
    factors: tuple[RiskFactor, ...]
    requires_human_approval: bool
    requires_strong_verification: bool
    authorised: bool = False
    execution_permitted: bool = False