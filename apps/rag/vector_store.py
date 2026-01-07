import os
import numpy as np
import faiss
import pickle
from sentence_transformers import SentenceTransformer
from django.conf import settings
from pathlib import Path


class VectorStore:
    """FAISS-based vector store for document embeddings and similarity search"""
    
    def __init__(self):
        self.model = SentenceTransformer(settings.EMBEDDING_MODEL)
        self.dimension = self.model.get_sentence_embedding_dimension()
        self.index = None
        self.documents = []
        self.vector_store_path = Path(settings.VECTOR_STORE_PATH)
        self.vector_store_path.mkdir(parents=True, exist_ok=True)
        
        # Try to load existing index
        self.load_index()
    
    def load_index(self):
        """Load existing FAISS index and documents"""
        index_file = self.vector_store_path / 'faiss.index'
        docs_file = self.vector_store_path / 'documents.pkl'
        
        if index_file.exists() and docs_file.exists():
            try:
                self.index = faiss.read_index(str(index_file))
                with open(docs_file, 'rb') as f:
                    self.documents = pickle.load(f)
                print(f"Loaded vector store with {len(self.documents)} documents")
            except Exception as e:
                print(f"Error loading index: {e}")
                self._create_new_index()
        else:
            self._create_new_index()
    
    def _create_new_index(self):
        """Create a new FAISS index"""
        self.index = faiss.IndexFlatL2(self.dimension)
        self.documents = []
    
    def save_index(self):
        """Save FAISS index and documents to disk"""
        index_file = self.vector_store_path / 'faiss.index'
        docs_file = self.vector_store_path / 'documents.pkl'
        
        faiss.write_index(self.index, str(index_file))
        with open(docs_file, 'wb') as f:
            pickle.dump(self.documents, f)
    
    def add_documents(self, documents):
        """
        Add documents to the vector store
        
        Args:
            documents: List of dicts with 'id', 'title', 'content', 'metadata'
        """
        if not documents:
            return
        
        # Generate embeddings
        texts = [f"{doc['title']} {doc['content']}" for doc in documents]
        embeddings = self.model.encode(texts, show_progress_bar=True)
        
        # Add to FAISS index
        self.index.add(np.array(embeddings).astype('float32'))
        
        # Store document metadata
        self.documents.extend(documents)
        
        # Save to disk
        self.save_index()
        
        print(f"Added {len(documents)} documents to vector store")
    
    def search(self, query, k=3):
        """
        Search for similar documents
        
        Args:
            query: Search query string
            k: Number of top results to return
            
        Returns:
            List of documents with similarity scores
        """
        if self.index is None or self.index.ntotal == 0:
            return []
        
        # Generate query embedding
        query_embedding = self.model.encode([query])
        
        # Search in FAISS
        k = min(k, self.index.ntotal)  # Don't search for more than available
        distances, indices = self.index.search(
            np.array(query_embedding).astype('float32'), 
            k
        )
        
        # Prepare results
        results = []
        for i, (dist, idx) in enumerate(zip(distances[0], indices[0])):
            if idx < len(self.documents):
                doc = self.documents[idx].copy()
                doc['similarity_score'] = 1 / (1 + float(dist))  # Convert distance to similarity
                results.append(doc)
        
        return results
    
    def clear_index(self):
        """Clear the entire index"""
        self._create_new_index()
        self.save_index()
    
    def rebuild_from_db(self):
        """Rebuild vector store from database documents"""
        from apps.rag.models import Document as DBDocument
        
        # Clear existing index
        self.clear_index()
        
        # Get all active documents from database
        db_docs = DBDocument.objects.filter(is_active=True)
        
        if not db_docs.exists():
            print("No documents found in database")
            return
        
        # Convert to format expected by add_documents
        documents = [
            {
                'id': doc.id,
                'title': doc.title,
                'content': doc.content,
                'metadata': doc.metadata
            }
            for doc in db_docs
        ]
        
        # Add to vector store
        self.add_documents(documents)


# Global vector store instance
_vector_store = None


def get_vector_store():
    """Get or create global vector store instance"""
    global _vector_store
    if _vector_store is None:
        _vector_store = VectorStore()
    return _vector_store
