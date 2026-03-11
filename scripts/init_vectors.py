"""Initialize Qdrant vector collections with health supplement data."""
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
import hashlib

# Connect to Qdrant
client = QdrantClient(url="http://localhost:6333", timeout=10)

def create_collections():
    """Create vector collections for products, compliance rules, and FAQ."""

    # Products collection
    try:
        client.delete_collection("products")
    except:
        pass

    client.create_collection(
        collection_name="products",
        vectors_config=VectorParams(size=384, distance=Distance.COSINE),
    )

    # Compliance rules collection
    try:
        client.delete_collection("compliance_rules")
    except:
        pass

    client.create_collection(
        collection_name="compliance_rules",
        vectors_config=VectorParams(size=384, distance=Distance.COSINE),
    )

    # FAQ collection
    try:
        client.delete_collection("faq")
    except:
        pass

    client.create_collection(
        collection_name="faq",
        vectors_config=VectorParams(size=384, distance=Distance.COSINE),
    )

    print("Collections created successfully")

def generate_mock_embedding(text: str, size: int = 384):
    """Generate deterministic mock embedding from text."""
    hash_obj = hashlib.sha256(text.encode())
    hash_bytes = hash_obj.digest()

    # Extend hash to desired size
    extended = hash_bytes * (size // len(hash_bytes) + 1)
    extended = extended[:size]

    # Convert to floats in [-1, 1]
    embedding = [(b / 127.5) - 1.0 for b in extended]
    return embedding

def populate_products():
    """Populate products collection with sample data."""
    products = [
        {
            "product_id": 1,
            "name": "Omega-3 Fish Oil",
            "category": "Supplements",
            "ingredients": "Fish Oil, EPA, DHA",
            "benefits": "Supports heart health and brain function",
            "price": 29.99,
            "stock_status": "In Stock",
            "content": "Omega-3 Fish Oil - High-quality omega-3 fatty acids from wild-caught fish. Supports heart health and brain function. Contains EPA and DHA.",
        },
        {
            "product_id": 2,
            "name": "Vitamin D3",
            "category": "Vitamins",
            "ingredients": "Cholecalciferol 5000 IU",
            "benefits": "Supports bone health and immune system",
            "price": 19.99,
            "stock_status": "In Stock",
            "content": "Vitamin D3 - Essential vitamin for calcium absorption and immune function. 5000 IU per serving.",
        },
        {
            "product_id": 3,
            "name": "Probiotic Complex",
            "category": "Digestive Health",
            "ingredients": "10 Billion CFU, 10 Strains",
            "benefits": "Supports digestive health and gut flora",
            "price": 34.99,
            "stock_status": "In Stock",
            "content": "Probiotic Complex - Multi-strain probiotic formula for optimal gut health. 10 billion CFU with 10 different strains.",
        },
        {
            "product_id": 4,
            "name": "Collagen Peptides",
            "category": "Beauty",
            "ingredients": "Hydrolyzed Collagen Type I & III",
            "benefits": "Supports skin elasticity and joint health",
            "price": 39.99,
            "stock_status": "Low Stock",
            "content": "Collagen Peptides - Grass-fed bovine collagen for skin, hair, and nails. Supports skin elasticity and joint health.",
        },
        {
            "product_id": 5,
            "name": "Magnesium Glycinate",
            "category": "Minerals",
            "ingredients": "Magnesium 400mg",
            "benefits": "Supports muscle relaxation and sleep quality",
            "price": 24.99,
            "stock_status": "In Stock",
            "content": "Magnesium Glycinate - Highly absorbable form of magnesium for better sleep. Supports muscle relaxation and sleep quality.",
        },
    ]

    points = []
    for product in products:
        embedding = generate_mock_embedding(product["content"])
        point = PointStruct(
            id=product["product_id"],
            vector=embedding,
            payload=product,
        )
        points.append(point)

    client.upsert(collection_name="products", points=points)
    print(f"Inserted {len(points)} products")

def populate_compliance_rules():
    """Populate compliance rules collection with regulatory guidelines."""
    rules = [
        {
            "rule_id": 1,
            "title": "Prohibited Therapeutic Claims",
            "content": "Health supplements cannot claim to treat, cure, or prevent diseases. Avoid terms like '治疗', '治愈', '疗效', 'cure', 'treat', 'therapy'.",
            "category": "Therapeutic Claims",
            "severity": "High",
        },
        {
            "rule_id": 2,
            "title": "Disease-Specific Claims",
            "content": "Cannot claim to address specific diseases like cancer, diabetes, hypertension, heart disease. Use general wellness language instead.",
            "category": "Disease Claims",
            "severity": "High",
        },
        {
            "rule_id": 3,
            "title": "Structure/Function Claims",
            "content": "Allowed to describe how nutrients support normal structure or function of the body. Use terms like 'supports', 'maintains', 'promotes'.",
            "category": "Allowed Claims",
            "severity": "Low",
        },
        {
            "rule_id": 4,
            "title": "Ingredient Disclosure",
            "content": "All active ingredients must be clearly listed with amounts. Cannot hide proprietary blends without disclosure.",
            "category": "Labeling",
            "severity": "Medium",
        },
    ]

    points = []
    for rule in rules:
        embedding = generate_mock_embedding(rule["content"])
        point = PointStruct(
            id=rule["rule_id"],
            vector=embedding,
            payload=rule,
        )
        points.append(point)

    client.upsert(collection_name="compliance_rules", points=points)
    print(f"Inserted {len(points)} compliance rules")

def populate_faq():
    """Populate FAQ collection with common questions."""
    faqs = [
        {
            "faq_id": 1,
            "question": "How long does shipping take?",
            "answer": "Standard shipping takes 3-5 business days. Express shipping is available for 1-2 day delivery.",
            "category": "Shipping",
        },
        {
            "faq_id": 2,
            "question": "What is your return policy?",
            "answer": "We offer a 30-day money-back guarantee. Products must be unopened and in original packaging.",
            "category": "Returns",
        },
        {
            "faq_id": 3,
            "question": "Are your products third-party tested?",
            "answer": "Yes, all our products are tested by independent laboratories for purity and potency.",
            "category": "Quality",
        },
        {
            "faq_id": 4,
            "question": "How do I earn membership points?",
            "answer": "Earn 1 point per dollar spent. Gold members earn 1.5x points. Points can be redeemed for discounts.",
            "category": "Membership",
        },
    ]

    points = []
    for faq in faqs:
        content = f"{faq['question']} {faq['answer']}"
        embedding = generate_mock_embedding(content)
        point = PointStruct(
            id=faq["faq_id"],
            vector=embedding,
            payload=faq,
        )
        points.append(point)

    client.upsert(collection_name="faq", points=points)
    print(f"Inserted {len(points)} FAQs")

if __name__ == "__main__":
    create_collections()
    populate_products()
    populate_compliance_rules()
    populate_faq()
    print("\nVector database initialized successfully")
