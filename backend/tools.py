from mock_api.service import get_sales as service_get_sales


def get_sales(period: str = "this_month"):
    data = service_get_sales(period)

    if data is None:
        return {
            "success": False,
            "error": "Invalid sales period"
        }

    return {
        "success": True,
        "period": period,
        "total_sales": data["total_sales"],
        "total_value": data["total_value"]
    }
def compare_sales(current_period: str, previous_period: str):
    current = get_sales(current_period)
    previous = get_sales(previous_period)

    difference = current["total_value"] - previous["total_value"]
    percentage_change = (difference / previous["total_value"]) * 100

    return {
        "current_period": current_period,
        "current_sales_count": current["total_sales"],
        "current_sales_value": current["total_value"],

        "previous_period": previous_period,
        "previous_sales_count": previous["total_sales"],
        "previous_sales_value": previous["total_value"],

        "value_difference": difference,
        "value_percentage_change": percentage_change
    }



if __name__ == "__main__":
    result = compare_sales("this_month","last_month")
    print(result)