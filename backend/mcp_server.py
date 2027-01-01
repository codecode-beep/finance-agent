"""Finance MCP server: read-only tools over the transactions database."""
from datetime import date

from mcp.server import MCPServer

from db import get_connection

mcp = MCPServer("finance")


def dollars(cents: int) -> str:
    """15935 -> '159.35'"""
    return f"{cents / 100:.2f}"


def month_range(month: str) -> tuple[date, date]:
    """'2026-11' -> (2026-11-01, 2026-12-01)"""
    year, mon = map(int, month.split("-"))
    start = date(year, mon, 1)
    end = date(year + 1, 1, 1) if mon == 12 else date(year, mon + 1, 1)
    return start, end


@mcp.tool()
def spending_summary(month: str, category: str | None = None) -> dict:
    """Get total spending for one month, broken down by category.

    Args:
        month: The month in YYYY-MM format, for example 2026-11.
        category: Optional. Only include this category: food, shopping,
            transport, entertainment, bills or health.
    """
    start, end = month_range(month)

    query = """
        SELECT category,
               SUM(amount_cents)           AS total_cents,
               COUNT(*)                    AS count,
               ARRAY_AGG(id ORDER BY date) AS transaction_ids
        FROM transactions
        WHERE date >= %s AND date < %s
    """
    params = [start, end]
    if category:
        query += " AND category = %s"
        params.append(category.lower())
    query += " GROUP BY category ORDER BY total_cents DESC"

    with get_connection() as conn:
        rows = conn.execute(query, params).fetchall()

    grand_total = sum(r["total_cents"] for r in rows)

    return {
        "month": month,
        "total": dollars(grand_total),
        "by_category": [
            {
                "category": r["category"],
                "total": dollars(r["total_cents"]),
                "count": r["count"],
                "transaction_ids": r["transaction_ids"],
            }
            for r in rows
        ],
    }

@mcp.tool()
def get_transactions(
    start_date: str,
    end_date: str,
    category: str | None = None,
    merchant: str | None = None,
    limit: int = 50,
) -> dict:
    """List individual transactions between two dates (inclusive), newest first.

    Args:
        start_date: First day to include, in YYYY-MM-DD format.
        end_date: Last day to include, in YYYY-MM-DD format.
        category: Optional. Only this category.
        merchant: Optional. Only merchants whose name contains this text, e.g. 'amazon'.
        limit: Maximum number of transactions to return (default 50, max 200).
    """
    query = """
        SELECT id, date, merchant, amount_cents, category
        FROM transactions
        WHERE date BETWEEN %s AND %s
    """
    params = [start_date, end_date]
    if category:
        query += " AND category = %s"
        params.append(category.lower())
    if merchant:
        query += " AND merchant ILIKE %s"
        params.append(f"%{merchant}%")
    query += " ORDER BY date DESC, id DESC LIMIT %s"
    params.append(min(limit, 200))

    with get_connection() as conn:
        rows = conn.execute(query, params).fetchall()

    return {
        "count": len(rows),
        "transactions": [
            {
                "id": r["id"],
                "date": r["date"].isoformat(),
                "merchant": r["merchant"],
                "amount": dollars(r["amount_cents"]),
                "category": r["category"],
            }
            for r in rows
        ],
    }

if __name__ == "__main__":
    mcp.run()