from customer_support_chat.app.core.settings import get_settings
from langchain_core.tools import tool
from langchain_core.runnables import RunnableConfig
import sqlite3
from typing import Dict

settings = get_settings()
db = settings.SQLITE_DB_PATH


@tool
def get_membership_info(*, config: RunnableConfig) -> Dict:
    """Get the user's membership tier, points balance, and benefits."""
    configuration = config.get("configurable", {})
    user_id = configuration.get("user_id", None)
    if not user_id:
        raise ValueError("No user ID configured.")

    conn = sqlite3.connect(db)
    cursor = conn.cursor()

    query = """
    SELECT
        user_id, membership_tier, points_balance,
        tier_benefits, points_expiry_date
    FROM memberships
    WHERE user_id = ?
    """
    cursor.execute(query, (user_id,))
    row = cursor.fetchone()

    if not row:
        cursor.close()
        conn.close()
        return {"error": f"No membership found for user {user_id}."}

    column_names = [column[0] for column in cursor.description]
    result = dict(zip(column_names, row))

    cursor.close()
    conn.close()

    return result


@tool
def redeem_points(
    points_to_redeem: int,
    reward_item: str,
    *,
    config: RunnableConfig
) -> str:
    """Redeem membership points for rewards."""
    configuration = config.get("configurable", {})
    user_id = configuration.get("user_id", None)
    if not user_id:
        raise ValueError("No user ID configured.")

    conn = sqlite3.connect(db)
    cursor = conn.cursor()

    # Check current points balance
    cursor.execute(
        "SELECT points_balance FROM memberships WHERE user_id = ?",
        (user_id,)
    )
    row = cursor.fetchone()
    if not row:
        conn.close()
        return f"No membership found for user {user_id}."

    current_points = row[0]
    if current_points < points_to_redeem:
        conn.close()
        return f"Insufficient points. Current balance: {current_points}, required: {points_to_redeem}."

    # Deduct points
    new_balance = current_points - points_to_redeem
    cursor.execute(
        "UPDATE memberships SET points_balance = ? WHERE user_id = ?",
        (new_balance, user_id)
    )
    conn.commit()

    conn.close()
    return f"Successfully redeemed {points_to_redeem} points for {reward_item}. New balance: {new_balance} points."
