from fastapi import APIRouter, HTTPException

from api.lead_service import process_lead_text
from api.schemas import LeadRequest, LeadResponse

router = APIRouter()


@router.post("/process-lead", response_model=LeadResponse)
async def process_lead(request: LeadRequest) -> LeadResponse:
    try:
        return process_lead_text(request.text)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"{type(e).__name__}: {e}",
        ) from e
