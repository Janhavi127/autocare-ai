
import asyncio
from mcp import Client


async def main():
    async with Client("http://127.0.0.1:8001/mcp") as client:
        print("Connected to:", client.server_info.name)

        result = await client.list_tools()

        print("\nAvailable MCP tools:")

        for tool in result.tools:
            print("-", tool.name)


if __name__ == "__main__":
    asyncio.run(main())
