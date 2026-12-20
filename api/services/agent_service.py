import uuid

from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

from financemate_bot.agent import root_agent


APP_NAME = "financemate"

# Maintain sessions while the API process is running.
session_service = InMemorySessionService()

# Initialize the ADK runner.
runner = Runner(
    agent=root_agent,
    app_name=APP_NAME,
    session_service=session_service
)


async def generate_response(
    user_id: str,
    message: str,
    session_id: str | None = None
) -> dict:
    """
    Send a user message to FinanceMate and retrieve
    the final response from the Google ADK agent.
    """

    if not user_id.strip():
        raise ValueError("User ID cannot be empty.")

    if not message.strip():
        raise ValueError("Message cannot be empty.")

    if session_id is None:
        session_id = str(uuid.uuid4())

    try:
        # Check whether the conversation session exists.
        session = await session_service.get_session(
            app_name=APP_NAME,
            user_id=user_id,
            session_id=session_id
        )

        # Create a new session if necessary.
        if session is None:
            await session_service.create_session(
                app_name=APP_NAME,
                user_id=user_id,
                session_id=session_id
            )

        # Convert the message into ADK-compatible content.
        new_message = types.Content(
            role="user",
            parts=[
                types.Part(text=message)
            ]
        )

        response_text = ""


        input_tokens = 0
        output_tokens = 0
        total_tokens = 0

        # Execute the agent asynchronously.
        async for event in runner.run_async(
            user_id=user_id,
            session_id=session_id,
            new_message=new_message
        ):

            usage = getattr(event, "usage_metadata", None)

            if usage:

                input_tokens += (
                    getattr(usage, "prompt_token_count", 0) or 0
                )

                output_tokens += (
                    getattr(usage, "candidates_token_count", 0) or 0
                )

                total_tokens += (
                    getattr(usage, "total_token_count", 0) or 0
                )

            # Collect the final agent response.
            if event.is_final_response():

                if event.content and event.content.parts:
                    response_text = "\n".join(
                        part.text.strip()
                        for part in event.content.parts
                        if part.text and part.text.strip()
                    )

        if not response_text:
            raise RuntimeError(
                "FinanceMate did not generate a response."
            )

        return {
            "status": "success",
            "session_id": session_id,
            "message": response_text,
            "token_usage": {
                "input_tokens": input_tokens,
                "output_tokens": output_tokens,
                "total_tokens": total_tokens
            }
        }

    except Exception as e:
        raise RuntimeError(
            f"FinanceMate agent execution failed: {str(e)}"
        ) from e