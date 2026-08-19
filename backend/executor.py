from backend.tool_registry import TOOLS


def execute_tool(tool_name: str, arguments: dict):

    if tool_name not in TOOLS:
        return {
            "success": False,
            "error": f"Unknown tool: {tool_name}"
        }

    tool = TOOLS[tool_name]["function"]

    return tool(**arguments)

if __name__ == "__main__":

    result = execute_tool(
        "compare_sales",
        {
            "current_period": "this_month",
            "previous_period": "last_month"
        }
    )

    print(result)