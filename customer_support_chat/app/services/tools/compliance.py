from vectorizer.app.vectordb.vectordb import VectorDB
from customer_support_chat.app.core.settings import get_settings
from langchain_core.tools import tool
import logging
from typing import List, Dict
import re

logger = logging.getLogger(__name__)

settings = get_settings()
compliance_vectordb = VectorDB(table_name="compliance", collection_name="compliance_rules")


@tool
def check_health_claim_compliance(
    product_name: str,
    claim_text: str,
) -> Dict:
    """
    Check if a health claim complies with regulations.
    Detects prohibited therapeutic claims (疗效声称) for health supplements.
    """
    # Prohibited keywords for health supplements in China
    prohibited_keywords = [
        "治疗", "治愈", "疗效", "药用", "医治", "根治", "消除疾病",
        "cure", "treat", "therapy", "medical", "disease",
        "癌症", "肿瘤", "糖尿病", "高血压", "心脏病",
        "cancer", "tumor", "diabetes", "hypertension"
    ]

    violations = []
    for keyword in prohibited_keywords:
        if keyword in claim_text.lower():
            violations.append(keyword)

    # Search compliance database for similar violations
    search_results = compliance_vectordb.search(claim_text, limit=2)

    compliance_info = []
    for result in search_results:
        payload = result.payload
        compliance_info.append({
            "rule_id": payload.get("rule_id"),
            "rule_text": payload.get("rule_text"),
            "category": payload.get("category"),
            "similarity": result.score,
        })

    return {
        "product_name": product_name,
        "claim_text": claim_text,
        "is_compliant": len(violations) == 0,
        "violations": violations,
        "compliance_rules": compliance_info,
        "recommendation": "Remove therapeutic claims and use approved health function descriptions." if violations else "Claim appears compliant."
    }


@tool
def search_compliance_rules(
    query: str,
    limit: int = 2,
) -> List[Dict]:
    """Search for compliance rules and regulations based on a query."""
    search_results = compliance_vectordb.search(query, limit=limit)

    rules = []
    for result in search_results:
        payload = result.payload
        rules.append({
            "rule_id": payload.get("rule_id"),
            "rule_text": payload.get("rule_text"),
            "category": payload.get("category"),
            "source": payload.get("source"),
            "chunk": payload.get("content"),
            "similarity": result.score,
        })
    return rules
