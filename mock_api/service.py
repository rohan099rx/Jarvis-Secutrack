from mock_api.data import sales_data


def get_sales(period: str):
    return sales_data.get(period)