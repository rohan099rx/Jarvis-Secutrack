sales_data = {
    "this_month": {
        "total_sales": 125,
        "total_value": 450000
    },
    "last_month": {
        "total_sales": 135,
        "total_value": 600000
    }
}

# Additional mock datasets for demo
analytics_summary = {
    "revenue": {
        "this_month": 450000,
        "last_month": 600000,
        "qoq_change": -25.0
    },
    "active_users": {
        "this_month": 10234,
        "last_month": 9800,
        "growth": 4.4
    },
    "top_channels": [
        {"name": "organic", "revenue": 220000},
        {"name": "paid", "revenue": 150000},
        {"name": "partners", "revenue": 80000}
    ]
}

users = {
    "u123": {
        "id": "u123",
        "name": "Alice Johnson",
        "role": "sales_manager",
        "permissions": ["view_sales", "run_reports"]
    },
    "u456": {
        "id": "u456",
        "name": "Bob Lee",
        "role": "analyst",
        "permissions": ["view_sales"]
    }
}

mock_notes = {
    "help": "Ask me about sales, comparisons, or analytics."
}