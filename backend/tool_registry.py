from backend.tools import get_sales, compare_sales


TOOLS = {
    "get_sales": {
        "function": get_sales,
        "description": "Get sales data for a specific period",
        "parameters": {
            "type": "object",
            "properties": {
                "period": {
                    "type": "string",
                    "description": "Sales period such as this_month or last_month"
                }
            },
            "required": ["period"]
        }
    },

    "compare_sales": {
        "function": compare_sales,
        "description": "Compare sales between two periods",
        "parameters": {
            "type": "object",
            "properties": {
                "current_period": {
                    "type": "string",
                    "description": "The current sales period"
                },
                "previous_period": {
                    "type": "string",
                    "description": "The previous sales period"
                }
            },
            "required": ["current_period", "previous_period"]
        }
    }
}