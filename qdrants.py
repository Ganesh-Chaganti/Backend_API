import io
import uuid
from docx import Document
from qdrant_client import QdrantClient
from qdrant_client.http.models import Distance, VectorParams
from sentence_transformers import SentenceTransformer
import os

# Load Qdrant connection from .env
QDRANT_HOST = os.getenv("QDRANT_HOST", "localhost")
QDRANT_PORT = int(os.getenv("QDRANT_PORT", 6333))

model = SentenceTransformer("all-MiniLM-L6-v2")
qdrant = QdrantClient(host=QDRANT_HOST, port=QDRANT_PORT)

# Ensure collection exists
def init_collection():
    qdrant.recreate_collection(
        collection_name="questions",
        vectors_config=VectorParams(size=384, distance=Distance.COSINE)
    )

init_collection()

def store_questions(content):
    doc = Document(io.BytesIO(content))
    questions = [p.text for p in doc.paragraphs if p.text.endswith("?")]
    if not questions:
        return 0

    embeddings = model.encode(questions)

    qdrant.upsert(
        collection_name="questions",
        points=[
            {"id": str(uuid.uuid4()), "vector": embeddings[i], "payload": {"text": questions[i]}}
            for i in range(len(questions))
        ]
    )
    return len(questions)

def search_questions(job_desc: str):
    embedding = model.encode([job_desc])[0]
    results = qdrant.search(
        collection_name="questions",
        query_vector=embedding,
        limit=5
    )
    return results