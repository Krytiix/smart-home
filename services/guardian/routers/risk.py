from fastapi import APIRouter, HTTPException
from pydantic import ValidationError
from models.action import ActionRequest
from models.risk import RiskAssessment
from services.risk_service import risk_service
from policies.risk_registry import BASELINE_RISKS

router = APIRouter(
    prefix="/api/v1/risk",
    tags=["Risk Assessment"],
)

@router.post("/assess", response_model=RiskAssessment)
def assess_action(request: ActionRequest):
    try:

        return risk_service.assess_action(request)

    except ValidationError as exc:
        raise HTTPException(
            status_code=422,
            detail={
                "code": "INVALID_ACTION_PARAMETERS",
                "errors": exc.errors(
                    include_url=False,
                    include_context=False,
                    include_input=False,
                ),
            },
        ) from exc

    except ValueError as exc:
        raise HTTPException(
            status_code=422,
            detail={
                "code": "INVALID_ACTION_REQUEST",
                "message": str(exc),
            },
        ) from exc


@router.get("/registry")
def get_risk_registry():
    return [
        {
            "capability": capability.value,
            "risk_level": risk.value,
            "risk_label": risk.name.lower(),
        }
        for capability, risk
        in BASELINE_RISKS.items()
    ]