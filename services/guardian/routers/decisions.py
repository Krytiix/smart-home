import logging
from fastapi import APIRouter, HTTPException
from pydantic import ValidationError
from models.action import ActionRequest
from models.decision import PolicyDecision
from services.evaluation_service import evaluation_service
from policies.permission_registry import (
    CAPABILITY_PERMISSIONS,
    PERMISSION_REGISTRY_VERSION
)

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix = "/api/v1/decisions",
    tags = ["Policy Evaluation"]
)

@router.post("/evaluate", response_model = PolicyDecision)
def evaluate_action(request: ActionRequest):
    try:
        return evaluation_service.evaluate_action(request)

    except ValidationError as exc:
        raise HTTPException(
            status_code = 422,
            detail = {
                "code": "INVALID_ACTION_PARAMETERS",
                "errors": exc.errors(
                    include_url = False,
                    include_context = False,
                    include_input = False
                ),
            },
        ) from exc

    except ValueError as exc:
        raise HTTPException(
            status_code = 422,
            detail = {
                "code": "INVALID_ACTION_REQUEST",
                "message": str(exc)
            }
        ) from exc

    except Exception as exc:
        logger.exception("Guardian decision request failed")

        raise HTTPException(
            status_code = 503,
            detail = {
                "code": "EVALUATION_UNAVAILABLE",
                "message": (
                    "Guardian could not safely "
                    "evaluate this action."
                ),
                "execution_permitted": False
            }
        ) from exc

@router.get("/permissions")
def get_permission_registry():
    return {
        "version": PERMISSION_REGISTRY_VERSION,

        "permissions": [
            {
                "capability": capability.value,
                "allowed_identity_types": sorted(
                    identity.value
                    for identity
                    in rule.allowed_identity_types
                ),
                "allowed_origins": sorted(
                    origin.value
                    for origin
                    in rule.allowed_origins
                ),
                "requires_human_approval": (
                    rule.requires_human_approval
                ),
                "requires_strong_verification": (
                    rule.requires_strong_verification
                )
            }

            for capability, rule
            in CAPABILITY_PERMISSIONS.items()
        ]
    }