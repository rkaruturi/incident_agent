# Knowledge Base Upload & Customization Guide

## 📚 How the Knowledge Base Works

The system uses a **built-in knowledge base** (`knowledge_base.py`) that contains common DevOps issues, symptoms, root causes, and remediation steps. The remediation agent searches this KB and enhances findings with AI.

---

## 🔧 Option 1: Edit the Existing Knowledge Base

### Location
`knowledge_base.py` in the project root

### Structure
```python
KNOWLEDGE_BASE = {
    "category_name": {  # e.g., "database", "application"
        "issue_type": {  # e.g., "connection_timeout"
            "symptoms": [
                "List of keywords/patterns that indicate this issue",
                "e.g., timeout, connection failed"
            ],
            "root_causes": [
                "Possible reasons for the issue",
                "e.g., Database server is down"
            ],
            "remediation_steps": [
                "Step-by-step fix instructions",
                "e.g., Check database server status"
            ],
            "prevention": [
                "How to prevent this in future",
                "e.g., Set up monitoring"
            ],
            "severity": "critical|high|medium|low",
            "impact": "Description of business impact"
        }
    }
}
```

### Example: Add a New Issue

**1. Open `knowledge_base.py`**

**2. Add your issue** to an existing category or create new:

```python
# Add to existing "application" category
"application": {
    # ... existing issues ...
    
    # NEW ISSUE
    "disk_full": {
        "symptoms": [
            "no space left on device",
            "disk full",
            "write failed",
            "enospc"
        ],
        "root_causes": [
            "Log files consuming disk space",
            "Database files growing too large",
            "Temporary files not cleaned up",
            "Insufficient disk allocation"
        ],
        "remediation_steps": [
            "Identify largest files: du -sh /* | sort -rh | head -10",
            "Clean up old log files",
            "Rotate logs immediately",
            "Increase disk space if needed",
            "Set up log rotation policy",
            "Add disk usage monitoring alerts"
        ],
        "prevention": [
            "Implement automatic log rotation",
            "Set up disk space monitoring (alert at 80%)",
            "Schedule regular cleanup jobs",
            "Use centralized logging to reduce local storage"
        ],
        "severity": "critical",
        "impact": "Application cannot write data, may crash or hang"
    }
}
```

**3. Save the file** - Changes take effect immediately (restart Streamlit app)

---

## 📤 Option 2: Upload Custom Knowledge Base JSON

### Step 1: Create Your KB JSON File

Create a file named `custom_kb.json`:

```json
{
  "my_custom_category": {
    "specific_issue": {
      "symptoms": ["error keyword 1", "error keyword 2"],
      "root_causes": ["Cause 1", "Cause 2"],
      "remediation_steps": [
        "Step 1: Do something",
        "Step 2: Do something else"
      ],
      "prevention": ["Prevention tip 1"],
      "severity": "high",
      "impact": "Service degradation"
    }
  }
}
```

### Step 2: Load Custom KB at Runtime

**Option A: Manual merge** - Edit `knowledge_base.py`:

```python
import json

# At the end of knowledge_base.py
def load_custom_kb(filepath):
    """Load and merge custom knowledge base from JSON file."""
    try:
        with open(filepath, 'r') as f:
            custom_kb = json.load(f)
        
        # Merge with existing KB
        for category, issues in custom_kb.items():
            if category in KNOWLEDGE_BASE:
                KNOWLEDGE_BASE[category].update(issues)
            else:
                KNOWLEDGE_BASE[category] = issues
        
        print(f"✅ Loaded custom KB from {filepath}")
    except Exception as e:
        print(f"❌ Failed to load custom KB: {e}")

# Auto-load if file exists
import os
if os.path.exists("custom_kb.json"):
    load_custom_kb("custom_kb.json")
```

**Option B: UI Upload** (add to Streamlit app):

Add this to `app.py` sidebar:

```python
# In sidebar area
st.subheader("📤 Upload Custom KB")
kb_file = st.file_uploader("Upload KB JSON", type=["json"])
if kb_file:
    custom_kb = json.load(kb_file)
    # Merge logic here
    st.success("Custom KB loaded!")
```

---

## 🔍 Option 3: RAG-Style Vector Search (Advanced)

For large knowledge bases (hundreds of issues), implement vector search:

### Install Dependencies
```bash
pip install chromadb sentence-transformers
```

### Create Vector KB

**1. Create `vector_kb.py`:**

```python
import chromadb
from chromadb.utils import embedding_functions

class VectorKnowledgeBase:
    def __init__(self):
        self.client = chromadb.Client()
        self.embedding_fn = embedding_functions.SentenceTransformerEmbeddingFunction(
            model_name="all-MiniLM-L6-v2"
        )
        self.collection = self.client.create_collection(
            name="devops_kb",
            embedding_function=self.embedding_fn
        )
    
    def add_documents(self, documents):
        """Add documents to vector store.
        
        documents = [
            {
                "id": "db_timeout_1",
                "text": "Database connection timeout...",
                "metadata": {"category": "database", "severity": "high"}
            }
        ]
        """
        self.collection.add(
            documents=[doc["text"] for doc in documents],
            metadatas=[doc["metadata"] for doc in documents],
            ids=[doc["id"] for doc in documents]
        )
    
    def search(self, query, n_results=3):
        """Search for similar issues."""
        results = self.collection.query(
            query_texts=[query],
            n_results=n_results
        )
        return results
```

**2. Update `remediation_agent.py`:**

```python
from vector_kb import VectorKnowledgeBase

class RemediationAgent(BaseAgent):
    def __init__(self):
        super().__init__("RemediationAgent")
        self.vector_kb = VectorKnowledgeBase()  # Add this
    
    def _search_kb(self, issue):
        # Use vector search instead of keyword matching
        pattern = issue.get("pattern", "")
        results = self.vector_kb.search(pattern, n_results=1)
        # Process results...
```

---

## 📝 Quick Reference: KB Categories

Current categories in the system:
- `database` - DB connection, queries, schema
- `application` - Crashes, memory, null pointers
- `configuration` - Missing configs, env vars
- `network` - Timeouts, API failures, DNS
- `authentication` - Auth failures, token issues

**Best Practice:** Match your log categories to KB categories for better matching.

---

## 🎯 Testing Your Knowledge Base

### Test New KB Entry

**1. Create test log:**
```
2024-12-11 ERROR No space left on device
2024-12-11 CRITICAL Write failed: ENOSPC
```

**2. Upload to system**

**3. Check results:**
- Should detect "disk full" issue
- Should show your remediation steps
- Should match KB (✅ indicator)

---

## 💡 Tips for Effective Knowledge Base

1. **Use specific symptoms** - Include exact error messages
2. **Prioritize actionable steps** - Each step should be executable
3. **Add commands where possible** - e.g., `systemctl restart nginx`
4. **Include monitoring setup** - Prevention is key
5. **Update regularly** - Add new issues as you discover them
6. **Team collaboration** - Share KB across DevOps team

---

## 🔄 Knowledge Base Workflow

```
1. Incident occurs
2. System analyzes logs
3. KB search for matching patterns
4. AI enhances with context
5. Runbook generated
6. Team follows runbook
7. Post-mortem: Update KB with learnings ← Important!
```

---

## 📊 KB Statistics

Current system includes:
- **10 issue types** across 5 categories
- **85+ remediation steps**
- **40+ prevention tips**
- **Pattern matching** on symptoms

**Your custom KB can be unlimited in size!**

---

## ❓ FAQ

**Q: Do I need to restart the app after updating KB?**  
A: Yes, restart Streamlit to reload `knowledge_base.py`

**Q: Can I have multiple KB files?**  
A: Yes, use the merge function to combine multiple JSON files

**Q: What if no KB match is found?**  
A: System falls back to AI-only analysis (still works!)

**Q: Can I delete the default KB?**  
A: Yes, but you'll lose the pre-built remediation steps

**Q: How do I share KB with my team?**  
A: Store `knowledge_base.py` or `custom_kb.json` in version control

---

**Need Help?** Check `knowledge_base.py` for examples of all 10 built-in issues!
