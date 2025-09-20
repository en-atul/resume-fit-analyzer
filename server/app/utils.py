from pypdf import PdfReader
from typing import List, Dict, Any
import os
import io
import chromadb
from openai import OpenAI
from langchain_openai import OpenAIEmbeddings
from langchain.text_splitter import RecursiveCharacterTextSplitter
import numpy as np
import json

def extract_text_from_pdf_bytes(pdf_bytes: bytes) -> str:
    reader = PdfReader(io.BytesIO(pdf_bytes))
    texts = []
    for page in reader.pages:
        try:
            texts.append(page.extract_text() or "")
        except Exception:
            texts.append("")
    return "\n".join(texts)

def get_embeddings(texts: List[str], openai_api_key: str):
    emb = OpenAIEmbeddings(openai_api_key=openai_api_key)
    vectors = [emb.embed_query(t) for t in texts]
    return np.array(vectors)

class ChromaDBManager:
    def __init__(self, host="localhost", port=8001):
        self.client = chromadb.HttpClient(host=host, port=port)
        self.embeddings = OpenAIEmbeddings()
        
        self.resume_collection = self.client.get_or_create_collection(
            name="resumes",
            metadata={"hnsw:space": "cosine"}
        )
        self.job_collection = self.client.get_or_create_collection(
            name="jobs", 
            metadata={"hnsw:space": "cosine"}
        )
        
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
            length_function=len,
        )
    
    def store_resume(self, resume_id: str, resume_text: str, metadata: Dict[str, Any] = None):
        """Store resume in ChromaDB with chunking"""
        chunks = self.text_splitter.split_text(resume_text)
        embeddings = self.embeddings.embed_documents(chunks)
        
        ids = [f"{resume_id}_chunk_{i}" for i in range(len(chunks))]
        metadatas = []
        for i, chunk in enumerate(chunks):
            chunk_metadata = {
                "resume_id": resume_id,
                "chunk_index": i,
                "chunk_text": chunk[:100] + "..." if len(chunk) > 100 else chunk,
                **(metadata or {})
            }
            metadatas.append(chunk_metadata)
        
        self.resume_collection.add(
            ids=ids,
            embeddings=embeddings,
            documents=chunks,
            metadatas=metadatas
        )
        
        return len(chunks)
    
    def store_job(self, job_id: str, job_text: str, metadata: Dict[str, Any] = None):
        """Store job description in ChromaDB"""
        chunks = self.text_splitter.split_text(job_text)
        embeddings = self.embeddings.embed_documents(chunks)
        
        ids = [f"{job_id}_chunk_{i}" for i in range(len(chunks))]
        metadatas = []
        for i, chunk in enumerate(chunks):
            chunk_metadata = {
                "job_id": job_id,
                "chunk_index": i,
                "chunk_text": chunk[:100] + "..." if len(chunk) > 100 else chunk,
                **(metadata or {})
            }
            metadatas.append(chunk_metadata)
        
        self.job_collection.add(
            ids=ids,
            embeddings=embeddings,
            documents=chunks,
            metadatas=metadatas
        )
        
        return len(chunks)
    
    def find_similar_resumes(self, query_text: str, n_results: int = 5):
        """Find similar resumes based on query"""
        query_embedding = self.embeddings.embed_query(query_text)
        results = self.resume_collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results
        )
        return results
    
    def find_similar_jobs(self, query_text: str, n_results: int = 5):
        """Find similar jobs based on query"""
        query_embedding = self.embeddings.embed_query(query_text)
        results = self.job_collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results
        )
        return results
    
    def get_collection_stats(self):
        """Get statistics about stored data"""
        resume_count = self.resume_collection.count()
        job_count = self.job_collection.count()
        return {
            "resume_chunks": resume_count,
            "job_chunks": job_count,
            "total_chunks": resume_count + job_count
        }
