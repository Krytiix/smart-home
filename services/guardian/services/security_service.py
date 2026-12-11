from config import settings
from models.security import (
    SecurityMode,
    DefaultDecision,
    SecurityStatus
)
from services.policy_service import policy_service
from models.capability import Capability
from policies.risk_registry import BASELINE_RISKS
from policies.permission_registry import CAPABILITY_PERMISSIONS
from services.evaluation_service import evaluation_service


class SecurityService:
    def get_status(self) -> SecurityStatus:
        constitution = policy_service.get_constitution()

        return SecurityStatus(
            mode = SecurityMode.ENFORCING,
            default_decision = DefaultDecision.DENY,
            enforcement_enabled = settings.guardian_enforcement_enabled,
            execution_enabled = settings.guardian_execution_enabled,
            constitution_loaded = True,
            constitution_version = constitution.version,
            policy_count = len(constitution.policies),
            risk_engine_ready = set(BASELINE_RISKS) == set(Capability),
            policy_engine_ready = (
                set(CAPABILITY_PERMISSIONS) == set(Capability)
                and all(
                    capability == rule.capability
                    for capability, rule
                    in CAPABILITY_PERMISSIONS.items()
                )
                and not evaluation_service.evaluate_constitution()
            ),
            approval_system_ready = False,
            audit_system_ready = False
        )


security_service = SecurityService()