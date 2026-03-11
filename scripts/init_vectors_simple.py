"""Initialize Qdrant vector collections using HTTP API."""
import requests
import hashlib
import json

BASE_URL = "http://localhost:6333"

def generate_mock_embedding(text: str, size: int = 384):
    """Generate deterministic mock embedding from text."""
    hash_obj = hashlib.sha256(text.encode())
    hash_bytes = hash_obj.digest()
    extended = hash_bytes * (size // len(hash_bytes) + 1)
    extended = extended[:size]
    embedding = [(b / 127.5) - 1.0 for b in extended]
    return embedding

def create_collection(name: str):
    """Create a collection."""
    url = f"{BASE_URL}/collections/{name}"
    payload = {"vectors": {"size": 384, "distance": "Cosine"}}

    # Delete if exists
    requests.delete(url)

    # Create new
    response = requests.put(url, json=payload)
    if response.status_code == 200:
        print(f"Created collection: {name}")
    else:
        print(f"Failed to create {name}: {response.text}")

def insert_points(collection_name: str, points: list):
    """Insert points into a collection."""
    url = f"{BASE_URL}/collections/{collection_name}/points"
    payload = {"points": points}
    response = requests.put(url, json=payload)
    if response.status_code == 200:
        print(f"Inserted {len(points)} points into {collection_name}")
    else:
        print(f"Failed to insert points: {response.text}")

# Create collections
create_collection("products")
create_collection("compliance_rules")
create_collection("faq")

# Populate products
products = [
    {
        "id": 1,
        "vector": generate_mock_embedding("Omega-3 Fish Oil - High-quality omega-3 fatty acids from wild-caught fish. Supports heart health and brain function. Contains EPA and DHA."),
        "payload": {
            "product_id": 1,
            "name": "Omega-3 Fish Oil",
            "category": "Supplements",
            "ingredients": "Fish Oil, EPA, DHA",
            "benefits": "Supports heart health and brain function",
            "price": 29.99,
            "stock_status": "In Stock",
            "content": "Omega-3 Fish Oil - High-quality omega-3 fatty acids from wild-caught fish. Supports heart health and brain function. Contains EPA and DHA.",
        },
    },
    {
        "id": 2,
        "vector": generate_mock_embedding("Vitamin D3 - Essential vitamin for calcium absorption and immune function. 5000 IU per serving."),
        "payload": {
            "product_id": 2,
            "name": "Vitamin D3",
            "category": "Vitamins",
            "ingredients": "Cholecalciferol 5000 IU",
            "benefits": "Supports bone health and immune system",
            "price": 19.99,
            "stock_status": "In Stock",
            "content": "Vitamin D3 - Essential vitamin for calcium absorption and immune function. 5000 IU per serving.",
        },
    },
    {
        "id": 3,
        "vector": generate_mock_embedding("Probiotic Complex - Multi-strain probiotic formula for optimal gut health. 10 billion CFU with 10 different strains."),
        "payload": {
            "product_id": 3,
            "name": "Probiotic Complex",
            "category": "Digestive Health",
            "ingredients": "10 Billion CFU, 10 Strains",
            "benefits": "Supports digestive health and gut flora",
            "price": 34.99,
            "stock_status": "In Stock",
            "content": "Probiotic Complex - Multi-strain probiotic formula for optimal gut health. 10 billion CFU with 10 different strains.",
        },
    },
    {
        "id": 4,
        "vector": generate_mock_embedding("Collagen Peptides - Grass-fed bovine collagen for skin, hair, and nails. Supports skin elasticity and joint health."),
        "payload": {
            "product_id": 4,
            "name": "Collagen Peptides",
            "category": "Beauty",
            "ingredients": "Hydrolyzed Collagen Type I & III",
            "benefits": "Supports skin elasticity and joint health",
            "price": 39.99,
            "stock_status": "Low Stock",
            "content": "Collagen Peptides - Grass-fed bovine collagen for skin, hair, and nails. Supports skin elasticity and joint health.",
        },
    },
    {
        "id": 5,
        "vector": generate_mock_embedding("Magnesium Glycinate - Highly absorbable form of magnesium for better sleep. Supports muscle relaxation and sleep quality."),
        "payload": {
            "product_id": 5,
            "name": "Magnesium Glycinate",
            "category": "Minerals",
            "ingredients": "Magnesium 400mg",
            "benefits": "Supports muscle relaxation and sleep quality",
            "price": 24.99,
            "stock_status": "In Stock",
            "content": "Magnesium Glycinate - Highly absorbable form of magnesium for better sleep. Supports muscle relaxation and sleep quality.",
        },
    },
]

insert_points("products", products)

# Populate compliance rules
rules = [
    {
        "id": 1,
        "vector": generate_mock_embedding("Health supplements cannot claim to treat, cure, or prevent diseases. Avoid terms like '治疗', '治愈', '疗效', 'cure', 'treat', 'therapy'."),
        "payload": {
            "rule_id": 1,
            "title": "Prohibited Therapeutic Claims",
            "content": "Health supplements cannot claim to treat, cure, or prevent diseases. Avoid terms like '治疗', '治愈', '疗效', 'cure', 'treat', 'therapy'.",
            "category": "Therapeutic Claims",
            "severity": "High",
        },
    },
    {
        "id": 2,
        "vector": generate_mock_embedding("Cannot claim to address specific diseases like cancer, diabetes, hypertension, heart disease. Use general wellness language instead."),
        "payload": {
            "rule_id": 2,
            "title": "Disease-Specific Claims",
            "content": "Cannot claim to address specific diseases like cancer, diabetes, hypertension, heart disease. Use general wellness language instead.",
            "category": "Disease Claims",
            "severity": "High",
        },
    },
    {
        "id": 3,
        "vector": generate_mock_embedding("Allowed to describe how nutrients support normal structure or function of the body. Use terms like 'supports', 'maintains', 'promotes'."),
        "payload": {
            "rule_id": 3,
            "title": "Structure/Function Claims",
            "content": "Allowed to describe how nutrients support normal structure or function of the body. Use terms like 'supports', 'maintains', 'promotes'.",
            "category": "Allowed Claims",
            "severity": "Low",
        },
    },
    {
        "id": 4,
        "vector": generate_mock_embedding("All active ingredients must be clearly listed with amounts. Cannot hide proprietary blends without disclosure."),
        "payload": {
            "rule_id": 4,
            "title": "Ingredient Disclosure",
            "content": "All active ingredients must be clearly listed with amounts. Cannot hide proprietary blends without disclosure.",
            "category": "Labeling",
            "severity": "Medium",
        },
    },
]

insert_points("compliance_rules", rules)

# Populate FAQ
faqs = [
    {
        "id": 1,
        "vector": generate_mock_embedding("How long does shipping take? Standard shipping takes 3-5 business days. Express shipping is available for 1-2 day delivery."),
        "payload": {
            "faq_id": 1,
            "question": "How long does shipping take?",
            "answer": "Standard shipping takes 3-5 business days. Express shipping is available for 1-2 day delivery.",
            "category": "Shipping",
        },
    },
    {
        "id": 2,
        "vector": generate_mock_embedding("What is your return policy? We offer a 30-day money-back guarantee. Products must be unopened and in original packaging."),
        "payload": {
            "faq_id": 2,
            "question": "What is your return policy?",
            "answer": "We offer a 30-day money-back guarantee. Products must be unopened and in original packaging.",
            "category": "Returns",
        },
    },
    {
        "id": 3,
        "vector": generate_mock_embedding("Are your products third-party tested? Yes, all our products are tested by independent laboratories for purity and potency."),
        "payload": {
            "faq_id": 3,
            "question": "Are your products third-party tested?",
            "answer": "Yes, all our products are tested by independent laboratories for purity and potency.",
            "category": "Quality",
        },
    },
    {
        "id": 4,
        "vector": generate_mock_embedding("How do I earn membership points? Earn 1 point per dollar spent. Gold members earn 1.5x points. Points can be redeemed for discounts."),
        "payload": {
            "faq_id": 4,
            "question": "How do I earn membership points?",
            "answer": "Earn 1 point per dollar spent. Gold members earn 1.5x points. Points can be redeemed for discounts.",
            "category": "Membership",
        },
    },
]

insert_points("faq", faqs)

print("\nVector database initialized successfully")
