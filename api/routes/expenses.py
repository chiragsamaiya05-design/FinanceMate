from typing import Optional

from fastapi import APIRouter, HTTPException, Query

from financemate_bot.tools import get_expenses


router = APIRouter(
    prefix="/api/v1",
    tags=["Expenses"]
)


@router.get("/expenses")
def retrieve_expenses(
    category: Optional[str] = Query(
        default=None,
        description="Filter expenses by category"
    ),
    limit: int = Query(
        default=10,
        ge=1,
        le=100,
        description="Maximum number of expenses to retrieve"
    )
):
    """
    Retrieve expenses with optional category filtering.
    """

    try:
        result = get_expenses(
            category=category,
            limit=limit
        )

        if result["status"] == "error":
            raise HTTPException(
                status_code=500,
                detail=result["message"]
            )

        return {
            "status": "success",
            "message": "Expenses retrieved successfully.",
            "data": result
        }

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to retrieve expenses: {str(e)}"
        )