from langchain_pinecone import PineconeVectorStore
from langchain_openai import OpenAIEmbeddings
from pinecone import Pinecone
from app.core.config import settings


def get_vector_store():
    # Initialize Pinecone
    pc = Pinecone(api_key=settings.PINECONE_API_KEY)
    index = pc.Index(settings.PINECONE_INDEX)
    
    # Initialize embeddings with OpenRouter - using text-embedding-3-large for 3072 dimensions
    embeddings = OpenAIEmbeddings(
        api_key=settings.OPENROUTER_API_KEY,
        base_url="https://openrouter.ai/api/v1",
        model="openai/text-embedding-3-large",
        dimensions=3072
    )
    
    # Return Pinecone vector store
    return PineconeVectorStore(
        index=index,
        embedding=embeddings,
        text_key="text"
    )
