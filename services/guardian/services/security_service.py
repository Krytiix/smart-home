from config import settings
from models.security import (
    SecurityMode,
    DefaultDecision,
    SecurityStatus
)
from services.policy_service import policy_service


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
            policy_engine_ready = False,
            approval_system_ready = False,
            audit_system_ready = False
        )


security_service = SecurityService()