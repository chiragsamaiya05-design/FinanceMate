from fastapi import APIRouter, HTTPException, Query

from api.services.usage_service import get_usage_summary


router = APIRouter(
    prefix="/api/v1",
    tags=["AI Usage"]
)


@router.get("/usage")
def get_ai_usage(
    user_id: str = Query(
        ...,
        min_length=1,
        description="User identifier"
    )
):
    """
    Retrieve AI usage statistics for a user.
    """

    try:
        usage = get_usage_summary(user_id)

        return {
            "status": "success",
            "message": "AI usage retrieved successfully.",
            "data": usage
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to retrieve AI usage: {str(e)}"
        )