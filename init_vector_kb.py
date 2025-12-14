"""Script to initialize vector KB from existing knowledge bases and PDFs."""
import os
import sys
from vector_kb import VectorKnowledgeBase, upload_kb_document

def initialize_vector_kb():
    """Initialize vector knowledge base with existing data."""
    print("🚀 Initializing Vector Knowledge Base\n")
    
    kb = VectorKnowledgeBase()
    
    total_chunks = 0
    
    # 1. Load existing JSON KB if available
    json_kb_path = "examples/custom_kb_example.json"
    if os.path.exists(json_kb_path):
        print(f"📋 Loading JSON KB: {json_kb_path}")
        chunks = kb.add_json_kb(json_kb_path)
        total_chunks += chunks
    else:
        print(f"⚠️  JSON KB not found: {json_kb_path}")
    
    # 2. Load from knowledge_base directory if it exists
    kb_dir = "knowledge_base"
    if os.path.exists(kb_dir):
        print(f"\n📁 Scanning directory: {kb_dir}")
        
        # Load PDFs
        pdf_chunks = kb.load_directory(kb_dir, glob="**/*.pdf")
        total_chunks += pdf_chunks
        
        # Load text files
        txt_chunks = kb.load_directory(kb_dir, glob="**/*.txt")
        total_chunks += txt_chunks
        
        # Load markdown files
        md_chunks = kb.load_directory(kb_dir, glob="**/*.md")
        total_chunks += md_chunks
    else:
        print(f"\n💡 Tip: Create a '{kb_dir}' directory and add your KB documents (PDF, txt, md)")
    
    # 3. Show statistics
    print("\n✅ Vector KB Initialization Complete\n")
    stats = kb.get_stats()
    print("📊 Statistics:")
    print(f"   Total Chunks: {stats['total_chunks']}")
    print(f"   Embedding Model: {stats['embedding_model']}")
    print(f"   Storage: {stats['persist_directory']}")
    
    print("\n🔍 Testing search...")
    test_query = "database connection timeout"
    results = kb.search(test_query, k=2)
    
    if results:
        print(f"\n   Query: '{test_query}'")
        print(f"   Results: {len(results)}")
        for i, result in enumerate(results, 1):
            print(f"\n   {i}. Score: {result['similarity_score']:.3f}")
            print(f"      Category: {result['category']}")
            print(f"      Preview: {result['content'][:150]}...")
    else:
        print("   No results found (add more documents to KB)")
    
    print("\n" + "="*60)
    print("🎉 Vector KB is ready!")
    print("\nNext steps:")
    print("1. Add your KB documents to 'knowledge_base/' directory")
    print("2. Run: python init_vector_kb.py  (to re-index)")
    print("3. The system will automatically use vector search")
    print("="*60)

if __name__ == "__main__":
    try:
        initialize_vector_kb()
    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("\nMake sure you installed dependencies:")
        print("pip install chromadb langchain langchain-community sentence-transformers pypdf")
        sys.exit(1)
