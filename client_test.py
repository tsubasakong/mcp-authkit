import asyncio
from fastmcp import Client


async def main() -> None:
    # Ensure the server is running via HTTP at http://localhost:8000
    # and AuthKit is configured. This client will use OAuth flow.
    async with Client("http://localhost:8002/mcp/", auth="oauth") as client:
        assert await client.ping()
        # Try the demo tool
        result = await client.call_tool("add", {"a": 2, "b": 3})
        print("add(2, 3) =", result)


if __name__ == "__main__":
    asyncio.run(main())


