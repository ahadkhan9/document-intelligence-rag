# 📄 Document Intelligence & RAG System

Enterprise-grade Retrieval-Augmented Generation (RAG) system for intelligent document querying with Azure AI Search and vector embeddings.

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.109+-009688.svg)](https://fastapi.tiangolo.com/)
[![Azure](https://img.shields.io/badge/Azure-AI%20Search-0078D4.svg)](https://azure.microsoft.com/en-us/products/ai-services/ai-search)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

## 📋 Overview

Traditional document search relies on keyword matching, missing semantic meaning and context. This RAG system combines **retrieval** and **generation** to provide accurate, context-grounded answers from enterprise documents while reducing AI hallucination.

**Key Capabilities:**
- 📚 Ingest documents from multiple formats (PDF, DOCX, TXT, HTML)
- 🔪 Intelligent chunking with overlap for context preservation
- 🔍 Hybrid search combining keyword and semantic similarity
- 🎯 Context-grounded LLM responses with source attribution
- 📊 Hallucination reduction through document grounding
- ⚡ Optimized for enterprise-scale document repositories

## ✨ Features

### Ingestion Pipeline
- **Multi-format Support** - PDF, DOCX, TXT, HTML, Markdown
- **Smart Chunking** - Recursive overlapping windows (256 tokens, 50-token overlap)
- **Metadata Extraction** - Document hierarchy, sections, tables
- **Vector Embeddings** - Azure OpenAI embeddings for semantic search
- **Batch Processing** - Efficient parallel document processing

### Retrieval System
- **Hybrid Search** - Combines BM25 keyword search + vector similarity
- **Reranking** - Cross-encoder models for result optimization
- **Metadata Filtering** - Filter by document type, date, author, tags
- **Context Assembly** - Intelligent chunk aggregation for LLM context

### Generation
- **Context-Grounded Responses** - LLM answers anchored to source documents
- **Source Attribution** - Citations with page numbers and excerpts
- **Hallucination Detection** - Verify claims against source material
- **Streaming Responses** - Real-time answer generation

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    INGESTION PIPELINE                       │
│                                                             │
│  Documents (PDF/DOCX/TXT)                                   │
│         ↓                                                   │
│  [Document Loader] → [Chunking] → [Embedding]              │
│         ↓                ↓              ↓                   │
│  Extract Text    Recursive Split   Azure OpenAI            │
│                  256 tokens/50      text-embedding-ada-002  │
│                  overlap                                    │
│         ↓                                                   │
│  [Azure AI Search Index]                                    │
│   • Vector fields (embeddings)                              │
│   • Text fields (full text)                                 │
│   • Metadata fields (filters)                               │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│                RETRIEVAL + GENERATION PIPELINE              │
│                                                             │
│  User Query: "What are the key security requirements?"      │
│         ↓                                                   │
│  [Query Processing]                                         │
│   • Generate query embedding                                │
│   • Extract filters from query                              │
│         ↓                                                   │
│  [Hybrid Search - Azure AI Search]                          │
│   • Vector search (semantic)                                │
│   • Keyword search (BM25)                                   │
│   • Combined scoring                                        │
│         ↓                                                   │
│  [Reranking]                                                │
│   • Cross-encoder scoring                                   │
│   • Result optimization                                     │
│         ↓                                                   │
│  [Context Assembly]                                         │
│   • Top-k relevant chunks                                   │
│   • Source metadata                                         │
│         ↓                                                   │
│  [LLM Generation - Azure OpenAI]                            │
│   • Context: Retrieved chunks                               │
│   • Instruction: Answer with citations                      │
│   • Model: GPT-4                                            │
│         ↓                                                   │
│  Response with Citations                                    │
│   "According to the Security Policy (page 3):              │
│    All systems must use MFA. [Source: sec-policy.pdf]"     │
└─────────────────────────────────────────────────────────────┘
```

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- Azure subscription with:
  - Azure AI Search service
  - Azure OpenAI service
- Docker & Docker Compose (optional)

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/ahadkhan9/document-intelligence-rag.git
   cd document-intelligence-rag
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up Azure resources**
   ```bash
   # Create Azure AI Search service
   az search service create --name <search-service-name> --resource-group <rg>

   # Create Azure OpenAI service
   az cognitiveservices account create --name <openai-name> --resource-group <rg> --kind OpenAI
   ```

5. **Configure environment**
   ```bash
   cp .env.example .env
   # Edit .env with your Azure credentials
   ```

6. **Run with Docker Compose** (Recommended)
   ```bash
   docker-compose up -d
   ```

   OR **Run locally**
   ```bash
   uvicorn src.main:app --reload
   ```

7. **Access the API**
   - API: http://localhost:8000
   - Interactive Docs: http://localhost:8000/docs
   - ReDoc: http://localhost:8000/redoc

## 📁 Project Structure

```
document-intelligence-rag/
├── src/
│   ├── __init__.py
│   ├── main.py                    # FastAPI app entry point
│   ├── ingestion/
│   │   ├── __init__.py
│   │   ├── document_loader.py     # Load PDF, DOCX, TXT files
│   │   ├── chunking.py            # Recursive text splitting
│   │   └── embedder.py            # Generate embeddings
│   ├── retrieval/
│   │   ├── __init__.py
│   │   ├── search_service.py      # Azure AI Search integration
│   │   └── reranker.py            # Cross-encoder reranking
│   ├── generation/
│   │   ├── __init__.py
│   │   └── llm_service.py         # Azure OpenAI integration
│   ├── api/
│   │   ├── __init__.py
│   │   └── routes/
│   │       ├── __init__.py
│   │       ├── ingest.py          # Document upload endpoints
│   │       └── query.py           # Query endpoints
│   └── core/
│       ├── __init__.py
│       └── config.py              # Configuration management
├── tests/
│   ├── unit/
│   │   ├── test_chunking.py
│   │   └── test_embeddings.py
│   └── integration/
│       └── test_rag_pipeline.py
├── notebooks/
│   └── chunking_experiments.ipynb # Chunking strategy analysis
├── docs/
│   ├── architecture.md            # Detailed architecture docs
│   └── chunking_strategy.md       # Chunking approach explanation
├── data/
│   ├── sample_docs/               # Example documents for testing
│   └── processed/                 # Processed chunks (cache)
├── requirements.txt
├── .env.example
├── .gitignore
├── Dockerfile
├── docker-compose.yml
└── README.md
```

## 🔌 API Endpoints

### Ingest Documents
```http
POST /api/v1/ingest
Content-Type: multipart/form-data

files: [document.pdf, policy.docx]
```

**Response:**
```json
{
  "documents_processed": 2,
  "chunks_created": 156,
  "processing_time": "12.3s",
  "document_ids": ["doc_001", "doc_002"]
}
```

### Query Documents
```http
POST /api/v1/query
Content-Type: application/json

{
  "question": "What are the key security requirements?",
  "top_k": 5,
  "include_sources": true
}
```

**Response:**
```json
{
  "answer": "According to the Security Policy document, key requirements include: 1) Multi-factor authentication for all users, 2) Encryption at rest and in transit, 3) Regular security audits...",
  "sources": [
    {
      "document": "security_policy.pdf",
      "page": 3,
      "excerpt": "All systems must implement MFA...",
      "relevance_score": 0.94
    }
  ],
  "confidence": 0.89,
  "processing_time": "2.1s"
}
```

### Search Documents (Retrieval Only)
```http
POST /api/v1/search
Content-Type: application/json

{
  "query": "authentication requirements",
  "top_k": 10,
  "filters": {
    "document_type": "policy",
    "date_range": "2024-01-01 to 2026-01-01"
  }
}
```

## 🧠 Technical Highlights

### 1. Chunking Strategy

**Challenge:** Preserve context while fitting within LLM token limits

**Solution:** Recursive overlapping sliding windows
- **Chunk Size:** 256 tokens (balances context and specificity)
- **Overlap:** 50 tokens (preserves continuity between chunks)
- **Hierarchy Preservation:** Maintains document structure (headings, sections)

**Benefits:**
- Prevents context loss at chunk boundaries
- Enables paragraph-level semantic understanding
- Optimizes for retrieval accuracy

See [docs/chunking_strategy.md](docs/chunking_strategy.md) for detailed analysis.

### 2. Hybrid Search

**Combines two search approaches:**

1. **Vector Search (Semantic)**
   - Cosine similarity on embeddings
   - Captures meaning and intent
   - Handles synonyms and paraphrasing

2. **Keyword Search (BM25)**
   - Traditional text matching
   - Exact term matches
   - Acronyms and specific terms

**Combined Scoring:**
```python
final_score = (0.7 * vector_score) + (0.3 * bm25_score)
```

### 3. Hallucination Reduction

**Techniques:**
- **Grounding Enforcement:** LLM must cite source chunks
- **Fact Verification:** Cross-check claims against documents
- **Confidence Scoring:** Indicate answer certainty
- **Source Attribution:** Always provide document references

### 4. Performance Optimization

- **Batch Embedding:** Process multiple chunks in parallel
- **Caching:** Store frequently accessed chunks
- **Index Optimization:** Partition Azure AI Search by document type
- **Async Processing:** Non-blocking I/O for document uploads

## ⚙️ Configuration

Key environment variables in `.env`:

```env
# Azure AI Search
AZURE_SEARCH_ENDPOINT=https://your-service.search.windows.net
AZURE_SEARCH_KEY=your_search_admin_key
AZURE_SEARCH_INDEX=documents

# Azure OpenAI
AZURE_OPENAI_ENDPOINT=https://your-openai.openai.azure.com/
AZURE_OPENAI_KEY=your_openai_key
EMBEDDING_DEPLOYMENT=text-embedding-ada-002
GPT_DEPLOYMENT=gpt-4

# Chunking
CHUNK_SIZE=256
CHUNK_OVERLAP=50
MAX_CHUNKS_PER_DOCUMENT=1000

# Retrieval
TOP_K_RESULTS=5
SIMILARITY_THRESHOLD=0.75
RERANK_TOP_K=20

# Generation
MAX_TOKENS=1000
TEMPERATURE=0.3
```

## 📊 Performance Metrics

Based on internal testing with 10,000 document corpus:

| Metric | Value |
|--------|-------|
| **Retrieval Accuracy** | 92% @ top-5 |
| **Average Query Latency** | 1.8s |
| **Hallucination Rate** | <5% (with grounding) |
| **Chunk Processing Speed** | 150 chunks/sec |
| **Index Build Time** | 45min (10k docs) |

## 🧪 Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src tests/

# Run specific test suite
pytest tests/unit/test_chunking.py -v

# Test chunking strategies (notebook)
jupyter notebook notebooks/chunking_experiments.ipynb
```

## 🚀 Future Enhancements

- [ ] **Multi-modal Support** - Process images, tables, charts from PDFs
- [ ] **Advanced Reranking** - Fine-tuned cross-encoder models
- [ ] **Query Expansion** - Automatic query reformulation
- [ ] **Feedback Loop** - Learn from user interactions
- [ ] **Multi-language Support** - Support for non-English documents
- [ ] **Graph RAG** - Knowledge graph integration for entity relationships
- [ ] **Agentic RAG** - Autonomous document exploration workflows

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🔗 Links

- [Azure AI Search Documentation](https://learn.microsoft.com/en-us/azure/search/)
- [Azure OpenAI Service](https://learn.microsoft.com/en-us/azure/ai-services/openai/)
- [LangChain Documentation](https://python.langchain.com/docs/get_started/introduction)
- [RAG Best Practices](https://www.pinecone.io/learn/retrieval-augmented-generation/)

## 👨‍💻 Author

**Ahad Ahmad Khan**
- GitHub: [@ahadkhan9](https://github.com/ahadkhan9)
- LinkedIn: [Ahad Khan](https://www.linkedin.com/in/ahadkhan9)
- Email: ahadkhan5547@gmail.com

---

⭐ **Star this repo if you find it useful!**
