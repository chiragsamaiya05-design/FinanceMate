import asyncio

from api.services.agent_service import generate_response


async def main():

    print("\n--- FinanceMate Agent Test ---")

    response = await generate_response(
        user_id="test_user_001",
        message="What can you help me with?"
    )

    print("\nAgent Response:")
    print(response)


if __name__ == "__main__":
    asyncio.run(main())