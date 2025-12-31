from datetime import datetime
import os
import uuid
from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from sqlalchemy.orm import Session
from app.database.connection import get_db
from app.utils.auth_middleware import get_current_user
from app.ai_training.pinecone_client import index
from langchain_community.document_loaders import PyMuPDFLoader, TextLoader, Docx2txtLoader

router = APIRouter()


def extract_text_from_file(file: UploadFile, saved_path: str):
    print(f"[DEBUG] Extracting text from file: {file.filename}")

    ext = file.filename.split(".")[-1].lower()
    print(f"[DEBUG] File extension detected: {ext}")

    if ext == "pdf":
        loader = PyMuPDFLoader(saved_path)
    elif ext == "txt":
        loader = TextLoader(saved_path)
    elif ext == "docx":
        loader = Docx2txtLoader(saved_path)
    else:
        print(f"[ERROR] Unsupported file type: {ext}")
        raise HTTPException(status_code=400, detail=f"Unsupported file type: {ext}")

    docs = loader.load()
    print(f"[DEBUG] Text extraction completed | pages={len(docs)}")

    return docs


@router.post("/upload/document")
async def upload_document(
    file: UploadFile = File(...),
    user=Depends(get_current_user),
    db: Session = Depends(get_db)
):
    from langchain_text_splitters import RecursiveCharacterTextSplitter
    from langchain_openai import OpenAIEmbeddings
    from app.database.models import Document

    print(f"[INFO] Upload started | filename={file.filename}")

    user_id = user.id
    print(f"[INFO] User ID: {user_id}")

    os.makedirs("temp", exist_ok=True)
    upload_path = f"temp/{file.filename}"

    try:
        # Save file
        print("[DEBUG] Saving uploaded file...")
        with open(upload_path, "wb") as f:
            f.write(await file.read())

        print(f"[DEBUG] File saved at {upload_path}")

        # Extract text
        print("[DEBUG] Starting text extraction...")
        documents = extract_text_from_file(file, upload_path)

        # Split into chunks
        print("[DEBUG] Splitting document into chunks...")
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=500,
            chunk_overlap=100,
            separators=["\n\n", "\n", ".", "!", "?", " ", ""],
        )
        chunks = splitter.split_documents(documents)
        print(f"[DEBUG] Chunking completed | total_chunks={len(chunks)}")

        # Generate embeddings
        print("[DEBUG] Initializing embeddings model...")
        embeddings = OpenAIEmbeddings(
            openai_api_key=os.getenv("OPENROUTER_API_KEY"),
            model="text-embedding-3-large",
            openai_api_base="https://openrouter.ai/api/v1",
        )

        vectors = []
        print("[DEBUG] Generating embeddings...")
        for i, chunk in enumerate(chunks):
            print(f"[DEBUG] Embedding chunk {i + 1}/{len(chunks)}")
            vector = embeddings.embed_query(chunk.page_content)
            vectors.append({
                "id": f"doc_{user_id}_{file.filename}_{i}",
                "values": vector,
                "metadata": {
                    "user_id": user_id,
                    "text": chunk.page_content[:500],
                    "source": file.filename,
                    "uploaded_at": datetime.now().isoformat()
                }
            })

        print(f"[DEBUG] Total vectors generated: {len(vectors)}")

        # Store in Pinecone
        print("[DEBUG] Uploading vectors to Pinecone...")
        index.upsert(vectors=vectors, namespace=str(user_id))
        print("[INFO] Pinecone upsert successful")

        # Store in database
        print("[DEBUG] Saving document metadata to database...")
        doc = Document(
    id=str(uuid.uuid4()),
    user_id=user_id,
    filename=file.filename,
    file_size=file.size,
    file_type=file.content_type or "application/octet-stream",
    chunks_count=len(vectors)
)


        db.add(doc)
        db.commit()
        db.refresh(doc)
        print(f"[INFO] Document saved in DB | id={doc.id}")

        # Clean up
        os.remove(upload_path)
        print("[DEBUG] Temporary file removed")

        return {
            "id": str(doc.id),
            "name": file.filename,
            "size": file.size,
            "type": file.content_type,
            "uploadedAt": doc.created_at.isoformat(),
            "chunks_stored": len(vectors)
        }

    except Exception as e:
        print("[ERROR] Upload failed:", str(e))

        if os.path.exists(upload_path):
            os.remove(upload_path)
            print("[DEBUG] Temporary file removed after failure")

        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")
