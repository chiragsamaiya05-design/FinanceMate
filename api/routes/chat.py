from fastapi import APIRouter, HTTPException

from api.schemas.chat import ChatRequest
from api.schemas.response import ChatResponse, UsageInfo

from api.services.agent_service import generate_response

from api.services.usage_service import (
    check_usage_limit,
    record_usage,
    get_usage_summary,
    check_provider_limit
)


router = APIRouter(
    prefix="/api/v1",
    tags=["AI Chat"]
)


@router.post("/chat", response_model=ChatResponse)
async def chat_with_financemate(request: ChatRequest):

    user_id = request.user_id

    # 1. Check application usage limits
    limit_check = check_usage_limit(user_id)

    if not limit_check["allowed"]:
        raise HTTPException(
            status_code=429,
            detail=limit_check["message"]
        )

    # Check global Groq usage limit
    provider_check = check_provider_limit()

    if not provider_check["allowed"]:
        raise HTTPException(
            status_code=429,
            detail=provider_check["message"]
        )

    try:

        # 2. Execute FinanceMate agent
        agent_result = await generate_response(
            user_id=user_id,
            message=request.message,
            session_id=request.session_id
        )

        # 3. Record request usage
        token_usage = agent_result["token_usage"]

        record_usage(
            user_id=user_id,
            input_tokens=token_usage["input_tokens"],
            output_tokens=token_usage["output_tokens"]
        )

        # 4. Retrieve updated usage
        usage_summary = get_usage_summary(user_id)

        # 5. Return structured response
        return ChatResponse(
            status="success",
            message=agent_result["message"],
            session_id=agent_result["session_id"],
            usage=UsageInfo(
                daily_remaining=usage_summary["requests"]["daily_remaining"],
                monthly_remaining=usage_summary["requests"]["monthly_remaining"]
            )
        )

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=f"FinanceMate processing failed: {str(e)}"
        )