from fastapi import APIRouter, HTTPException
from models.policy import (
    Constitution,
    Policy,
    PolicyCategory,
    PolicyEffect
)
from services.policy_service import policy_service

router = APIRouter(
    prefix = "/api/v1/security",
    tags = ["Security Policies"]
)

@router.get("/constitution", response_model = Constitution)
def get_constitution():
    return policy_service.get_constitution()

@router.get("/constitution/integrity")
def get_constitution_integrity():
    constitution = policy_service.get_constitution()

    return {
        "version": constitution.version,
        "algorithm": "SHA-256",
        "hash": policy_service.get_integrity_hash(),
        "policy_count": len(constitution.policies)
    }

@router.get("/policies", response_model = list[Policy])
def get_policies(category: PolicyCategory | None = None, effect: PolicyEffect | None = None):
    return policy_service.get_policies(category = category, effect = effect)

@router.get("/policies/{policy_id}")
def get_policy(policy_id: str):
    policy = policy_service.get_policy(policy_id)

    if policy is None:
        raise HTTPException(
            status_code = 404,
            detail = "Security policy not found"
        )

    return policy