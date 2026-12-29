from data import TRANSACTIONS


def get_spending_by_category(category: str, month: str) -> dict:
    """Add up what was spent in one category in one month (month = 'YYYY-MM')."""
    matches = [
        t for t in TRANSACTIONS
        if t["category"] == category.lower() and t["date"].startswith(month)
    ]
    total = round(sum(t["amount"] for t in matches), 2)

    return {
        "category": category.lower(),
        "month": month,
        "total": total,
        "count": len(matches),
        "transaction_ids": [t["id"] for t in matches],
    }

# What Claude sees: the tool's name, what it does, and what inputs it needs.
TOOLS = [
    {
        "name": "get_spending_by_category",
        "description": (
            "Get the total amount the user spent in one category during one month, "
            "plus the IDs of the transactions included. Use this for any question "
            "about how much was spent on a category."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "category": {
                    "type": "string",
                    "enum": ["food", "shopping", "transport", "entertainment", "bills"],
                    "description": "The spending category.",
                },
                "month": {
                    "type": "string",
                    "description": "The month in YYYY-MM format, for example 2026-11.",
                },
            },
            "required": ["category", "month"],
        },
    }
]


def run_tool(name: str, tool_input: dict) -> dict:
    """Run the tool Claude asked for and return its result."""
    if name == "get_spending_by_category":
        return get_spending_by_category(**tool_input)
    return {"error": f"Unknown tool: {name}"}