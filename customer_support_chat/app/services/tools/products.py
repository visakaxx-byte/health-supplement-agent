from vectorizer.app.vectordb.vectordb import VectorDB
from customer_support_chat.app.core.settings import get_settings
from langchain_core.tools import tool
from langchain_core.runnables import RunnableConfig
import sqlite3
from typing import List, Dict

settings = get_settings()
db = settings.SQLITE_DB_PATH
products_vectordb = VectorDB(table_name="products", collection_name="products")


@tool
def search_products(
    query: str,
    limit: int = 3,
) -> List[Dict]:
    """Search for health supplement products based on a natural language query."""
    search_results = products_vectordb.search(query, limit=limit)

    products = []
    for result in search_results:
        payload = result.payload
        products.append({
            "product_id": payload["product_id"],
            "name": payload["name"],
            "category": payload["category"],
            "ingredients": payload["ingredients"],
            "benefits": payload["benefits"],
            "price": payload["price"],
            "stock_status": payload["stock_status"],
            "chunk": payload["content"],
            "similarity": result.score,
        })
    return products


@tool
def get_product_details(product_id: int) -> Dict:
    """Get detailed information about a specific product by its ID."""
    conn = sqlite3.connect(db)
    cursor = conn.cursor()

    query = """
    SELECT
        product_id, name, category, ingredients, benefits,
        dosage, warnings, price, stock_status
    FROM products
    WHERE product_id = ?
    """
    cursor.execute(query, (product_id,))
    row = cursor.fetchone()

    if not row:
        cursor.close()
        conn.close()
        return {"error": f"Product {product_id} not found."}

    column_names = [column[0] for column in cursor.description]
    result = dict(zip(column_names, row))

    cursor.close()
    conn.close()

    return result
