
import asyncio
from mcp import Client


async def main():
    async with Client("http://127.0.0.1:8001/mcp") as client:

        print("--- HUMAN HANDOFF TEST ---")

        result = await client.call_tool(
            "create_human_handoff",
            {
                "issue_summary": "Customer requests to speak with a service advisor.",
                "preferred_language": "English",
                "customer_id": 1,
                "appointment_id": 2
            }
        )

        for item in result.content:
            if hasattr(item, "text"):
                print(item.text)


if __name__ == "__main__":
    asyncio.run(main())
