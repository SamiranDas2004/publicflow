from pinecone import Pinecone
import os
from dotenv import load_dotenv

load_dotenv()

pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))

index_name = os.getenv("PINECONE_INDEX")

index = pc.Index(index_name)

def search_embeddings(query_vector, namespace, top_k=5):
    return index.query(vector=query_vector, namespace=namespace, top_k=top_k, include_metadata=True)
