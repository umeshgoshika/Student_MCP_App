
import asyncio
import json
import ollama

from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client


MODEL_NAME = "qwen2.5:3b"
MCP_SERVER_URL = "http://localhost:8000/mcp"


async def ask_agent_async(question, messages):

    # 1. Add the latest user question
    messages.append({
        "role": "user",
        "content": question
    })

    async with streamable_http_client(
        MCP_SERVER_URL
    ) as (read_stream, write_stream):

        async with ClientSession(
            read_stream,
            write_stream
        ) as session:

            await session.initialize()

            # 2. Discover available MCP tools
            tools = await session.list_tools()

            tools_list = []

            for tool in tools.tools:

                tools_list.append({
                    "type": "function",
                    "function": {
                        "name": tool.name,
                        "description": tool.description or "",
                        "parameters": tool.input_schema
                    }
                })

            # 3. Send question to Ollama
            response = ollama.chat(
                model=MODEL_NAME,
                messages=messages,
                tools=tools_list
            )

            assistant_message = response.message

            # 4. Save assistant response
            messages.append(assistant_message)

            # 5. Execute MCP tool calls
            if assistant_message.tool_calls:

                for tool_call in assistant_message.tool_calls:

                    function_name = tool_call.function.name
                    arguments = tool_call.function.arguments

                    result = await session.call_tool(
                        function_name,
                        arguments
                    )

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

                    messages.append({
                        "role": "tool",
                        "content": tool_result
                    })

                # 6. Generate final answer
                final_response = ollama.chat(
                    model=MODEL_NAME,
                    messages=messages
                )

                answer = final_response.message.content

            else:

                answer = assistant_message.content

            # 7. Save final answer
            messages.append({
                "role": "assistant",
                "content": answer
            })

            return answer


def ask_agent(question, messages):

    return asyncio.run(
        ask_agent_async(question, messages)
    )
