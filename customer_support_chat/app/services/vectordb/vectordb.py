# customer_support_chat/app/services/vectordb/vectordb.py
import os
import uuid
import hashlib
from qdrant_client import QdrantClient
from qdrant_client.http.models import Distance, VectorParams, PointStruct, Filter, FieldCondition, MatchValue
from customer_support_chat.app.core.settings import get_settings
from customer_support_chat.app.services.utils import get_qdrant_client
from customer_support_chat.app.services.vectordb.chunkenizer import recursive_character_splitting
from customer_support_chat.app.core.logger import logger

settings = get_settings()

class VectorDB:
    def __init__(self, collection_name):
        self.collection_name = collection_name
        self.client = get_qdrant_client()
        self.create_collection()

    def create_collection(self):
        try:
            self.client.get_collection(collection_name=self.collection_name)
            logger.info(f"Collection {self.collection_name} already exists")
        except:
            self.client.create_collection(
                collection_name=self.collection_name,
                vectors_config=VectorParams(size=384, distance=Distance.COSINE),
            )
            logger.info(f"Created new collection: {self.collection_name}")

    def generate_embedding(self, content):
        """Generate deterministic mock embeddings from text."""
        hash_obj = hashlib.sha256(content.encode())
        hash_bytes = hash_obj.digest()
        size = 384
        extended = hash_bytes * (size // len(hash_bytes) + 1)
        extended = extended[:size]
        embedding = [(b / 127.5) - 1.0 for b in extended]
        return embedding

    def upsert_vector(self, doc_id, chunk_text, embedding, url, chunk_index):
        chunk_id = str(uuid.uuid4())
        payload = {
            "url": url,
            "document_id": str(doc_id),
            "chunk_index": chunk_index,
            "chunk_text": chunk_text,
        }

        self.client.upsert(
            collection_name=self.collection_name,
            points=[
                PointStruct(id=chunk_id, vector=embedding, payload=payload)
            ]
        )

    def create_embeddings(self, docs):
        for doc_id, content, url in docs:
            if content is None:
                logger.warning(f"Skipping doc_id {doc_id} because content is None")
                continue

            chunks = recursive_character_splitting(content)
            for i, chunk in enumerate(chunks):
                try:
                    logger.info(f"Generating embedding for doc_id: {doc_id}, chunk: {i+1}")
                    embedding = self.generate_embedding(chunk)
                    self.upsert_vector(doc_id, chunk, embedding, url, i)
                except Exception as e:
                    logger.error(f"Failed to generate or store embedding for doc_id: {doc_id}, chunk: {i+1}, error: {str(e)}")

        logger.info("Completed generating embeddings for all documents")

    def search(self, query, k=3):
        import requests
        query_embedding = self.generate_embedding(query)
        url = f"{settings.QDRANT_URL}/collections/{self.collection_name}/points/search"
        payload = {
            "vector": query_embedding,
            "limit": k,
            "with_payload": True
        }
        response = requests.post(url, json=payload)
        if response.status_code == 200:
            result = response.json()["result"]
            # Convert to ScoredPoint-like objects
            from collections import namedtuple
            ScoredPoint = namedtuple('ScoredPoint', ['id', 'score', 'payload'])
            return [ScoredPoint(id=r['id'], score=r['score'], payload=r['payload']) for r in result]
        else:
            logger.error(f"Qdrant search failed: {response.text}")
            return []
