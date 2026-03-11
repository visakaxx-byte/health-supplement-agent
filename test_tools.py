"""Test individual tools to isolate the issue."""
import sys
sys.path.insert(0, '/Users/mac/Desktop/health-supplement-agent')

from customer_support_chat.app.services.tools import search_products, search_faq
from langchain_core.runnables import RunnableConfig

# Test search_products
print("Testing search_products...")
try:
    result = search_products.invoke({"query": "heart health", "limit": 2})
    print(f"Result type: {type(result)}")
    print(f"Result: {result}")
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "="*60 + "\n")

# Test search_faq
print("Testing search_faq...")
try:
    result = search_faq.invoke({"query": "shipping", "limit": 2})
    print(f"Result type: {type(result)}")
    print(f"Result: {result}")
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
