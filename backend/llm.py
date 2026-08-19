"""
LLM wrapper: prefer Ollama when available; otherwise provide a deterministic
mock LLM that maps common demo transcripts to tool calls using our local
tools. This lets the full stack be exercised without external AI dependencies.
"""

import json
from backend.executor import execute_tool
from backend.tool_registry import TOOLS


try:
    from ollama import chat  # type: ignore
    OLLAMA_AVAILABLE = True
except Exception:
    OLLAMA_AVAILABLE = False


def ask_llm(user_message):
    if OLLAMA_AVAILABLE:
        tool_info = {}

        for name, tool in TOOLS.items():
            tool_info[name] = {
                "description": tool["description"],
                "parameters": tool["parameters"]
            }

        prompt = f"""
You are JARVIS, an assistant for a business application.

Available tools:

{json.dumps(tool_info, indent=2)}

User request:
{user_message}

If the request requires a tool, respond ONLY with valid JSON:

{{
    "tool": "tool_name",
    "arguments": {{}}
}}

If no tool is required, respond:

{{
    "tool": null,
    "arguments": {{}}
}}
"""

        response = chat(
            model="llama3.2:3b",
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        return response.message.content

    # Fallback deterministic mapper for demo transcripts
    # Map simple user transcripts to a tool call
    text = user_message.lower()

    if "this month" in text and "sales" in text:
        return json.dumps({"tool": "get_sales", "arguments": {"period": "this_month"}})

    if "compare" in text and "last month" in text:
        return json.dumps({"tool": "compare_sales", "arguments": {"current_period": "this_month", "previous_period": "last_month"}})

    # default: ask no tool
    return json.dumps({"tool": None, "arguments": {}})


def generate_response(user_message, tool_result):
    # When Ollama is available, prefer it for phrasing; otherwise craft a simple reply
    if OLLAMA_AVAILABLE:
        prompt = f"""
You are JARVIS, a business assistant.

User asked:
{user_message}

The backend retrieved this result:
{json.dumps(tool_result, indent=2)}

Answer the user naturally and concisely.
Do not invent any information.
Only use the provided result.
"""

        response = chat(
            model="llama3.2:3b",
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        return response.message.content

    # Simple deterministic phrasing for demo
    if tool_result.get("success"):
        if "total_value" in tool_result:
            return f"{tool_result['period']}: {tool_result['total_sales']} sales, total value ₹{tool_result['total_value']:,}."
    if "current_period" in tool_result:
        return (f"{tool_result['current_period']}: {tool_result['current_sales_count']} sales (₹{tool_result['current_sales_value']:,}). "
                f"Previous {tool_result['previous_period']}: ₹{tool_result['previous_sales_value']:,}. Change: {tool_result['value_percentage_change']:.1f}%.")

    return "I don't have a tool for that yet."


def run_jarvis(user_message):
    result = ask_llm(user_message)

    try:
        tool_call = json.loads(result)
    except Exception:
        return "Failed to parse tool call from LLM"

    if tool_call.get("tool"):
        tool_result = execute_tool(
            tool_call["tool"],
            tool_call["arguments"]
        )

        return generate_response(
            user_message,
            tool_result
        )

    return "I don't have a tool for that yet."

if __name__ == "__main__":

    while True:
        user_message = input("You: ")

        if user_message.lower() == "exit":
            print("JARVIS: Goodbye!")
            break

        try:
            result = ask_llm(user_message)
            tool_call = json.loads(result)

            if tool_call["tool"]:
                tool_result = execute_tool(
                    tool_call["tool"],
                    tool_call["arguments"]
                )

                final_response = generate_response(
                    user_message,
                    tool_result
                )

                print("JARVIS:", final_response)

            else:
                print("JARVIS: I don't have a tool for that yet.")

        except Exception as e:
            print("JARVIS: Something went wrong.")
            print("Error:", e)