"""Vector-based Knowledge Base using LangChain and ChromaDB.

This provides semantic search over knowledge base documents including PDFs.
"""
import os
from typing import List, Dict, Any, Optional
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_community.document_loaders import (
    PyPDFLoader, 
    TextLoader, 
    JSONLoader,
    DirectoryLoader
)
from langchain_core.documents import Document
import json

class VectorKnowledgeBase:
    """Vector-based knowledge base with semantic search."""
    
    def __init__(self, persist_directory: str = "./chroma_db"):
        """Initialize vector KB.
        
        Args:
            persist_directory: Directory to persist vector DB
        """
        self.persist_directory = persist_directory
        
        # Use free HuggingFace embeddings (or OpenAI for better quality)
        self.embeddings = HuggingFaceEmbeddings(
            model_name="all-MiniLM-L6-v2",  # Fast, good quality, FREE
            model_kwargs={'device': 'cpu'}
        )
        
        # Text splitter for chunking documents
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=500,
            chunk_overlap=50,
            separators=["\n\n", "\n", ". ", " ", ""]
        )
        
        # Initialize or load vector store
        self.vectorstore = self._initialize_vectorstore()
    
    def _initialize_vectorstore(self) -> Chroma:
        """Initialize or load existing vector store."""
        if os.path.exists(self.persist_directory):
            print("📂 Loading existing vector KB...")
            return Chroma(
                persist_directory=self.persist_directory,
                embedding_function=self.embeddings
            )
        else:
            print("🆕 Creating new vector KB...")
            return Chroma(
                persist_directory=self.persist_directory,
                embedding_function=self.embeddings
            )
    
    def add_pdf(self, pdf_path: str, metadata: Optional[Dict] = None) -> int:
        """Add PDF document to knowledge base.
        
        Args:
            pdf_path: Path to PDF file
            metadata: Optional metadata (category, severity, etc.)
            
        Returns:
            Number of chunks added
        """
        print(f"📄 Processing PDF: {pdf_path}")
        
        # Load PDF
        loader = PyPDFLoader(pdf_path)
        documents = loader.load()
        
        # Add metadata
        if metadata:
            for doc in documents:
                doc.metadata.update(metadata)
                doc.metadata['source'] = pdf_path
        
        # Split into chunks
        chunks = self.text_splitter.split_documents(documents)
        
        # Add to vector store
        self.vectorstore.add_documents(chunks)
        # ChromaDB auto-persists when using persist_directory
        
        print(f"✅ Added {len(chunks)} chunks from PDF")
        return len(chunks)
    
    def add_json_kb(self, json_path: str) -> int:
        """Add structured JSON knowledge base.
        
        Args:
            json_path: Path to JSON KB file
            
        Returns:
            Number of entries added
        """
        print(f"📋 Processing JSON KB: {json_path}")
        
        with open(json_path, 'r') as f:
            kb_data = json.load(f)
        
        documents = []
        
        # Convert JSON structure to documents
        for category, issues in kb_data.items():
            for issue_type, issue_data in issues.items():
                # Create rich text representation
                text = f"""
Issue Category: {category}
Issue Type: {issue_type}
Severity: {issue_data.get('severity', 'unknown')}

Symptoms: {', '.join(issue_data.get('symptoms', []))}

Root Causes:
{chr(10).join('- ' + cause for cause in issue_data.get('root_causes', []))}

Remediation Steps:
{chr(10).join(f"{i+1}. {step}" for i, step in enumerate(issue_data.get('remediation_steps', [])))}

Prevention:
{chr(10).join('- ' + prev for prev in issue_data.get('prevention', []))}

Impact: {issue_data.get('impact', 'Unknown')}
"""
                
                doc = Document(
                    page_content=text,
                    metadata={
                        'category': category,
                        'issue_type': issue_type,
                        'severity': issue_data.get('severity', 'unknown'),
                        'source': 'structured_kb',
                        **issue_data
                    }
                )
                documents.append(doc)
        
        # Add to vector store
        if documents:
            self.vectorstore.add_documents(documents)
            # ChromaDB auto-persists when using persist_directory
            print(f"✅ Added {len(documents)} KB entries")
        
        return len(documents)
    
    def add_text_file(self, text_path: str, metadata: Optional[Dict] = None) -> int:
        """Add text file (runbook, docs, etc.).
        
        Args:
            text_path: Path to text file
            metadata: Optional metadata
            
        Returns:
            Number of chunks added
        """
        print(f"📝 Processing text file: {text_path}")
        
        loader = TextLoader(text_path)
        documents = loader.load()
        
        if metadata:
            for doc in documents:
                doc.metadata.update(metadata)
                doc.metadata['source'] = text_path
        
        chunks = self.text_splitter.split_documents(documents)
        self.vectorstore.add_documents(chunks)
        # ChromaDB auto-persists when using persist_directory
        
        print(f"✅ Added {len(chunks)} chunks from text file")
        return len(chunks)
    
    def load_directory(self, directory: str, glob: str = "**/*.pdf") -> int:
        """Load all documents from a directory.
        
        Args:
            directory: Directory path
            glob: File pattern (e.g., "**/*.pdf", "**/*.txt")
            
        Returns:
            Total chunks added
        """
        print(f"📁 Loading documents from: {directory}")
        
        # Determine loader based on glob pattern
        if glob.endswith('.pdf'):
            loader = DirectoryLoader(directory, glob=glob, loader_cls=PyPDFLoader)
        else:
            loader = DirectoryLoader(directory, glob=glob, loader_cls=TextLoader)
        
        documents = loader.load()
        chunks = self.text_splitter.split_documents(documents)
        
        if chunks:
            self.vectorstore.add_documents(chunks)
            # ChromaDB auto-persists when using persist_directory
            print(f"✅ Loaded {len(chunks)} chunks from {len(documents)} documents")
        
        return len(chunks)
    
    def search(self, query: str, k: int = 3, filter_metadata: Optional[Dict] = None) -> List[Dict[str, Any]]:
        """Semantic search in knowledge base.
        
        Args:
            query: Search query (error message, symptom, etc.)
            k: Number of results to return
            filter_metadata: Optional metadata filter (e.g., {'category': 'database'})
            
        Returns:
            List of matching KB entries with scores
        """
        # Perform similarity search
        if filter_metadata:
            results = self.vectorstore.similarity_search_with_score(
                query, k=k, filter=filter_metadata
            )
        else:
            results = self.vectorstore.similarity_search_with_score(query, k=k)
        
        # Format results
        formatted_results = []
        for doc, score in results:
            formatted_results.append({
                'content': doc.page_content,
                'metadata': doc.metadata,
                'similarity_score': float(score),
                'category': doc.metadata.get('category', 'unknown'),
                'severity': doc.metadata.get('severity', 'unknown')
            })
        
        return formatted_results
    
    def get_stats(self) -> Dict[str, Any]:
        """Get knowledge base statistics."""
        collection = self.vectorstore._collection
        count = collection.count()
        
        return {
            'total_chunks': count,
            'embedding_model': 'all-MiniLM-L6-v2',
            'persist_directory': self.persist_directory
        }

# Convenience function for easy upload
def upload_kb_document(file_path: str, category: str = None, severity: str = None) -> int:
    """Upload a document to the knowledge base.
    
    Args:
        file_path: Path to PDF, JSON, or text file
        category: Optional category (database, application, etc.)
        severity: Optional severity (critical, high, medium, low)
        
    Returns:
        Number of chunks/entries added
    """
    kb = VectorKnowledgeBase()
    
    metadata = {}
    if category:
        metadata['category'] = category
    if severity:
        metadata['severity'] = severity
    
    file_ext = os.path.splitext(file_path)[1].lower()
    
    if file_ext == '.pdf':
        return kb.add_pdf(file_path, metadata)
    elif file_ext == '.json':
        return kb.add_json_kb(file_path)
    elif file_ext in ['.txt', '.md']:
        return kb.add_text_file(file_path, metadata)
    else:
        raise ValueError(f"Unsupported file type: {file_ext}")

# Example usage
if __name__ == "__main__":
    # Initialize KB
    kb = VectorKnowledgeBase()
    
    # Example: Add your existing JSON KB
    # kb.add_json_kb("examples/custom_kb_example.json")
    
    # Example: Add a PDF runbook
    # kb.add_pdf("docs/incident_runbook.pdf", metadata={'category': 'database', 'severity': 'high'})
    
    # Example: Search
    # results = kb.search("database connection timeout", k=3)
    # for result in results:
    #     print(f"Score: {result['similarity_score']:.3f}")
    #     print(result['content'][:200])
    
    print(kb.get_stats())
