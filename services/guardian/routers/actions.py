from fastapi import APIRouter, HTTPException
from pydantic import ValidationError
from models.action import (
    ActionRequest,
    ActionValidationResult
)
from services.action_service import action_service

router = APIRouter(
    prefix = "/api/v1/actions",
    tags = ["Actions"]
)

@router.post("/validate", response_model = ActionValidationResult)
def validate_action(request: ActionRequest):
    try:
        return action_service.validate_action(request)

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
            },
        ) from exc