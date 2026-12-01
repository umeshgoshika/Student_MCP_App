
import asyncio
import json
import ollama

from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client


# Ollama model
MODEL_NAME = "qwen3:4b"

# MCP Server URL
MCP_SERVER_URL = "http://localhost:8000/mcp"


async def main():

    print("Connecting to MCP Server...")

    # Connect to MCP Server
    async with streamable_http_client(
        MCP_SERVER_URL
    ) as (read_stream, write_stream):

        async with ClientSession(
            read_stream,
            write_stream
        ) as session:

            # Initialize MCP connection
            await session.initialize()

            print("Connected to MCP Server!")

            # Discover available MCP tools
            tools = await session.list_tools()

            print("\nAvailable MCP Tools:")

            tools_list = []

            for tool in tools.tools:

                print(f"- {tool.name}")

                tools_list.append({
                    "type": "function",
                    "function": {
                        "name": tool.name,
                        "description": tool.description or "",
                        "parameters": tool.input_schema
                    }
                })

            # Conversation history
            messages = [
                {
                    "role": "system",
                    "content": (
                        "You are a Student Management AI Assistant. "
                        "Use the available tools whenever student "
                        "information or calculations are required. "
                        "Do not invent student information."
                    )
                }
            ]

            print("\nStudent Management AI Agent is ready!")
            print("Type 'exit' to stop the agent.\n")

            # Main agent loop
            while True:

                user_input = input("You: ").strip()

                if user_input.lower() in ["exit", "quit"]:
                    print("Agent: Goodbye!")
                    break

                if not user_input:
                    continue

                messages.append({
                    "role": "user",
                    "content": user_input
                })

                # Ask Qwen3 to decide whether to call a tool
                response = ollama.chat(
                    model=MODEL_NAME,
                    messages=messages,
                    tools=tools_list
                )

                assistant_message = response.message

                # Check whether Qwen3 requested a tool
                if assistant_message.tool_calls:

                    messages.append(assistant_message)

                    for tool_call in assistant_message.tool_calls:

                        function_name = tool_call.function.name

                        arguments = tool_call.function.arguments

                        print(f"\nCalling MCP Tool: {function_name}")

                        # Execute the requested MCP tool
                        result = await session.call_tool(
                            function_name,
                            arguments
                        )

                        # Convert MCP result into text
                        if result.structured_content is not None:

                            tool_result = json.dumps(
                                result.structured_content
                            )

                        else:

                            tool_result = "\n".join(
                                item.text
                                for item in result.content
                                if hasattr(item, "text")
                            )

                        print("Tool Result:", tool_result)

                        # Send tool result back to Qwen3
                        messages.append({
                            "role": "tool",
                            "content": tool_result
                        })

                    # Ask Qwen3 to generate final response
                    final_response = ollama.chat(
                        model=MODEL_NAME,
                        messages=messages
                    )

                    answer = final_response.message.content

                    print("\nAgent:", answer)

                    messages.append({
                        "role": "assistant",
                        "content": answer
                    })

                else:

                    answer = assistant_message.content

                    print("\nAgent:", answer)

                    messages.append({
                        "role": "assistant",
                        "content": answer
                    })


if __name__ == "__main__":
    asyncio.run(main())
