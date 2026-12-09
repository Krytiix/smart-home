from enum import Enum
from pydantic import BaseModel

class SecurityMode(str, Enum):
    ENFORCING = "enforcing",
    LOCKDOWN = "lockdown"

class DefaultDecision(str, Enum):
    DENY = "deny"

class SecurityStatus(BaseModel):
    mode: SecurityMode
    default_decision: DefaultDecision
    enforcement_enabled: bool
    execution_enabled: bool
    constitution_loaded: bool
    constitution_version: str
    policy_count: int
    risk_engine_ready: bool
    policy_engine_ready: bool
    approval_system_ready: bool
    audit_system_ready: bool