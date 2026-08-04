from __future__ import annotations

from fastapi import APIRouter

from app.api.schemas import FeedbackRequest, FeedbackResponse
from app.services.feedback_service import save_feedback


router = APIRouter(tags=["feedback"])


@router.post("/feedback", response_model=FeedbackResponse, status_code=201)
async def feedback(request: FeedbackRequest) -> FeedbackResponse:
    save_feedback(
        answer_id=request.answer_id,
        rating=request.rating,
        comment=request.comment,
    )
    return FeedbackResponse(status="saved")
