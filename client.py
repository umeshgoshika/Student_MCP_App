
import asyncio

from mcp import Client


async def main():

    # Connect to MCP Server
    async with Client("http://localhost:8000/mcp") as client:

        # Discover available tools
        tools = await client.list_tools()

        print("Available MCP Tools:")

        for tool in tools.tools:
            print(tool.name)

        # Call Tool 1
        result1 = await client.call_tool(
            "get_student_count",
            {}
        )

        print("\nTotal Students:")
        print(result1)


        # Call Tool 2
        result2 = await client.call_tool(
            "get_student_details",
            {"student_id": 1}
        )

        print("\nStudent Details:")
        print(result2)


        # Call Tool 3
        result3 = await client.call_tool(
            "calculate_average",
            {}
        )

        print("\nAverage Marks:")
        print(result3)


if __name__ == "__main__":
    asyncio.run(main())
