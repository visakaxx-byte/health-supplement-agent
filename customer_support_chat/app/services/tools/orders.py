from customer_support_chat.app.core.settings import get_settings
from langchain_core.tools import tool
from langchain_core.runnables import RunnableConfig
import sqlite3
from typing import List, Dict
from datetime import datetime

settings = get_settings()
db = settings.SQLITE_DB_PATH


@tool
def fetch_user_orders(*, config: RunnableConfig) -> List[Dict]:
    """Fetch all orders for the user along with order items and status."""
    configuration = config.get("configurable", {})
    user_id = configuration.get("user_id", None)
    if not user_id:
        raise ValueError("No user ID configured.")

    conn = sqlite3.connect(db)
    cursor = conn.cursor()

    query = """
    SELECT
        o.order_id, o.order_date, o.status, o.total_amount,
        oi.product_id, oi.product_name, oi.quantity, oi.price
    FROM
        orders o
        JOIN order_items oi ON o.order_id = oi.order_id
    WHERE
        o.user_id = ?
    ORDER BY o.order_date DESC
    """
    cursor.execute(query, (user_id,))
    rows = cursor.fetchall()
    column_names = [column[0] for column in cursor.description]
    results = [dict(zip(column_names, row)) for row in rows]

    cursor.close()
    conn.close()

    return results


@tool
def cancel_order(order_id: int, *, config: RunnableConfig) -> str:
    """Cancel a user's order."""
    configuration = config.get("configurable", {})
    user_id = configuration.get("user_id", None)
    if not user_id:
        raise ValueError("No user ID configured.")

    conn = sqlite3.connect(db)
    cursor = conn.cursor()

    # Check if the order exists and belongs to the user
    cursor.execute(
        "SELECT * FROM orders WHERE order_id = ? AND user_id = ?",
        (order_id, user_id),
    )
    order = cursor.fetchone()
    if not order:
        conn.close()
        return f"Order {order_id} not found for user {user_id}."

    # Update order status to cancelled
    cursor.execute(
        "UPDATE orders SET status = 'cancelled' WHERE order_id = ?",
        (order_id,),
    )
    conn.commit()

    if cursor.rowcount > 0:
        conn.close()
        return f"Order {order_id} successfully cancelled."
    else:
        conn.close()
        return f"Failed to cancel order {order_id}."
