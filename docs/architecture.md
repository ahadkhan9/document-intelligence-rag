# RAG System Architecture

## System Overview

The Document Intelligence & RAG System implements a production-grade Retrieval-Augmented Generation architecture optimized for enterprise document repositories. The system addresses the core challenge of LLM hallucination by grounding responses in verified source documents.

## Architecture Principles

1. **Separation of Concerns** - Distinct ingestion, retrieval, and generation layers
2. **Cloud-Native** - Built for Azure with scalability in mind
3. **Observability** - Comprehensive logging and monitoring
4. **Flexibility** - Modular design for easy component swapping

---

## Core Components

### 1. Ingestion Pipeline

**Purpose:** Transform raw documents into searchable, semantically-rich chunks

#### Document Loader

**Supported Formats:**
- PDF (via PyPDF2)
- DOCX (via python-docx)
- TXT (plain text)
- HTML (via BeautifulSoup4)
- Markdown

**Processing Steps:**
1. Extract raw text from documents
2. Preserve document structure (headings, paragraphs, tables)
3. Extract metadata (title, author, creation date)
4. Handle multi-page documents with page tracking

**Key Class:** `DocumentLoader`
```python
class DocumentLoader:
    def load_pdf(self, file_path: str) -> Document:
        """Extract text and metadata from PDF"""
        pass

    def load_docx(self, file_path: str) -> Document:
        """Extract text and metadata from DOCX"""
        pass
```

#### Chunking Strategy

**Challenge:** Balance between context preservation and retrieval precision

**Solution:** Recursive Character Text Splitter with Overlap

**Configuration:**
- **Chunk Size:** 256 tokens (~1024 characters)
  - Rationale: Fits well within embedding model context (8191 tokens)
  - Balances specificity (find exact info) vs context (understand meaning)

- **Overlap:** 50 tokens (~200 characters)
  - Rationale: Prevents information loss at chunk boundaries
  - Enables sentences split across chunks to remain searchable

**Algorithm:**
```python
def recursive_split(text, chunk_size, overlap):
    """
    1. Try splitting by paragraphs (\\n\\n)
    2. If chunks too large, split by sentences (.)
    3. If still too large, split by character
    4. Add overlap by including last N tokens of previous chunk
    """
```

**Metadata Preservation:**
Each chunk retains:
- Document ID and title
- Page number (for PDFs)
- Section/heading hierarchy
- Chunk position in document

**See [chunking_strategy.md](chunking_strategy.md) for detailed analysis.**

#### Embedding Generation

**Model:** Azure OpenAI `text-embedding-ada-002`
- **Dimensions:** 1536
- **Max Input:** 8191 tokens
- **Cost:** $0.0001 / 1K tokens

**Process:**
1. Combine chunk text + metadata into embedding input
2. Call Azure OpenAI Embedding API
3. Receive 1536-dimensional dense vector
4. Store vector alongside chunk in Azure AI Search

**Batch Processing:**
- Process up to 16 chunks per API call
- Parallel requests for large documents
- Retry logic with exponential backoff

#### Azure AI Search Indexing

**Index Schema:**
```json
{
  "name": "documents",
  "fields": [
    {"name": "id", "type": "Edm.String", "key": true},
    {"name": "content", "type": "Edm.String", "searchable": true},
    {"name": "contentVector", "type": "Collection(Edm.Single)", "dimensions": 1536, "vectorSearchProfile": "vector-profile"},
    {"name": "documentId", "type": "Edm.String", "filterable": true},
    {"name": "title", "type": "Edm.String", "searchable": true, "filterable": true},
    {"name": "page", "type": "Edm.Int32", "filterable": true},
    {"name": "chunkIndex", "type": "Edm.Int32", "filterable": true},
    {"name": "createdAt", "type": "Edm.DateTimeOffset", "filterable": true, "sortable": true}
  ]
}
```

**Vector Search Configuration:**
- **Algorithm:** HNSW (Hierarchical Navigable Small World)
- **Metric:** Cosine similarity
- **Index Parameters:**
  - efConstruction: 400 (build quality)
  - efSearch: 500 (query quality)

---

### 2. Retrieval System

**Purpose:** Find most relevant chunks for a given query

#### Query Processing

**Input:** User natural language question
**Output:** Structured search request with filters

**Steps:**
1. Generate query embedding (same model as documents)
2. Extract temporal filters ("documents from last month")
3. Extract categorical filters ("only PDF files")
4. Identify intent (search, summarize, compare)

#### Hybrid Search

**Combines two complementary approaches:**

**Vector Search (Semantic):**
- Cosine similarity between query embedding and chunk embeddings
- Captures semantic meaning and intent
- Handles paraphrasing and synonyms
- Weight: 70%

**Keyword Search (BM25):**
- Traditional term frequency / inverse document frequency
- Exact matches for acronyms, product names, codes
- Handles rare/specific terms well
- Weight: 30%

**Azure AI Search Query:**
```python
search_client.search(
    search_text=query,  # For BM25
    vector_queries=[VectorizedQuery(
        vector=query_embedding,  # For semantic search
        k_nearest_neighbors=20,
        fields="contentVector"
    )],
    filter="documentType eq 'policy'",  # Metadata filtering
    top=5
)
```

#### Reranking

**Purpose:** Refine initial results for maximum relevance

**Process:**
1. Retrieve top-20 candidates from hybrid search
2. Use cross-encoder model to score query-chunk pairs
3. Re-sort by cross-encoder scores
4. Return top-5 final results

**Cross-Encoder Model:**
- `cross-encoder/ms-marco-MiniLM-L-6-v2`
- Considers full query-chunk interaction
- More accurate than bi-encoder (embedding) similarity
- Too slow for initial search, perfect for reranking

#### Context Assembly

**Purpose:** Prepare optimal context for LLM

**Strategy:**
1. Take top-K chunks (K=5 default)
2. Expand context by including adjacent chunks
3. De-duplicate overlapping content
4. Sort chronologically or by relevance
5. Format with source attribution

**Context Window Management:**
- Target: 3000-4000 tokens of context
- Reserve tokens for: prompt (500), response (1000)
- Truncate if needed, prioritize highest-scored chunks

---

### 3. Generation Layer

**Purpose:** Generate accurate, grounded responses using LLM

#### Azure OpenAI Integration

**Model:** GPT-4 (via Azure OpenAI)

**Configuration:**
- **Max Tokens:** 1000
- **Temperature:** 0.3 (low for factual responses)
- **Frequency Penalty:** 0.0
- **Presence Penalty:** 0.0

**Why GPT-4 (not GPT-3.5)?**
- Better instruction following for citation format
- More accurate factual recall
- Stronger reasoning for complex queries

#### Prompt Engineering

**System Prompt:**
```
You are a helpful AI assistant that answers questions based ONLY on the provided context documents.

Rules:
1. Only use information from the provided context
2. If the answer is not in the context, say "I don't have enough information to answer that"
3. Include citations in format [Source: document.pdf, Page X]
4. Be concise and direct
5. If multiple sources provide info, cite all relevant sources
```

**User Prompt Template:**
```
Context:
---
[Chunk 1 from security_policy.pdf, Page 3]
All systems must implement multi-factor authentication...

[Chunk 2 from access_guidelines.docx, Page 1]
MFA is required for all users accessing...
---

Question: {user_question}

Answer with citations:
```

#### Response Generation

**Process:**
1. Construct prompt with system instructions + context + question
2. Call Azure OpenAI Chat Completions API
3. Stream response tokens to user (real-time display)
4. Parse citations from response
5. Validate citations against source documents

**Streaming:**
```python
async for chunk in openai_client.chat.completions.create(
    model="gpt-4",
    messages=[...],
    stream=True
):
    yield chunk.choices[0].delta.content
```

#### Hallucination Detection

**Techniques:**

1. **Grounding Enforcement**
   - Instruction to only use provided context
   - Repeated emphasis in system prompt

2. **Citation Requirement**
   - Every claim must be cited
   - Forces model to reference sources

3. **Fact Verification** (Optional)
   - Compare generated claims against source chunks
   - Flag unsupported statements
   - Use NLI (Natural Language Inference) model

4. **Confidence Scoring**
   - Analyze citation coverage (% of response cited)
   - Check semantic similarity between response and sources
   - Return confidence score with answer

---

## Data Flow

### Ingestion Flow (Once per Document)

```
1. User uploads document.pdf
2. DocumentLoader extracts text → "Full document text..."
3. Chunker splits into chunks → [chunk1, chunk2, ..., chunkN]
4. Embedder generates vectors → [vec1, vec2, ..., vecN]
5. Azure AI Search indexes → Store chunks + vectors + metadata
```

### Query Flow (Per User Question)

```
1. User asks "What is the MFA policy?"
2. QueryProcessor:
   - Generate query embedding
   - Extract filters (none in this case)
3. Hybrid Search:
   - Vector search for semantic similarity
   - Keyword search for "MFA", "policy"
   - Combine scores
   - Return top-20 candidates
4. Reranker:
   - Score each candidate with cross-encoder
   - Re-sort, keep top-5
5. Context Assembly:
   - Gather top-5 chunks
   - Add metadata
   - Format for LLM
6. LLM Generation:
   - Construct prompt
   - Call GPT-4
   - Stream response
7. Return to user with citations
```

---

## Performance Optimization

### Current Bottlenecks

1. **Embedding Generation** (30-50ms per chunk)
   - **Solution:** Batch API calls, parallel processing

2. **Azure AI Search Latency** (50-100ms)
   - **Solution:** Geo-replication, caching frequent queries

3. **LLM Generation** (2-5 seconds)
   - **Solution:** Streaming for perceived speed, caching common queries

### Caching Strategy

**Redis Cache Layers:**

1. **Query Embedding Cache**
   - Key: hash(query_text)
   - Value: embedding vector
   - TTL: 24 hours

2. **Search Results Cache**
   - Key: hash(query + filters)
   - Value: retrieved chunks
   - TTL: 1 hour

3. **Response Cache**
   - Key: hash(question + context)
   - Value: generated response
   - TTL: 1 hour (only for deterministic queries)

### Scaling Strategy

**Current (Single Instance):**
- FastAPI on single container
- Azure AI Search Basic tier
- Azure OpenAI standard quotas

**Scale to 10K users:**
- Load balancer → Multiple FastAPI instances
- Azure AI Search Standard tier (partitions + replicas)
- Azure OpenAI provisioned throughput
- Redis cluster for distributed caching

---

## Security & Compliance

### Data Protection

1. **Encryption at Rest**
   - Azure AI Search: Automatic encryption
   - Azure Storage: Customer-managed keys

2. **Encryption in Transit**
   - TLS 1.2+ for all API calls
   - HTTPS-only endpoints

3. **Access Control**
   - Azure AD authentication
   - Role-based access (RBAC)
   - API key rotation

### PII Handling

- Option to redact PII before indexing
- Named Entity Recognition to detect sensitive data
- Configurable redaction rules

### Audit Logging

- Track all queries and responses
- Document access logs
- User attribution for compliance

---

## Monitoring & Observability

### Metrics

1. **System Health**
   - API response times (P50, P95, P99)
   - Error rates
   - Throughput (queries/second)

2. **RAG-Specific**
   - Retrieval accuracy (manual evaluation)
   - Hallucination rate
   - Citation coverage
   - Context relevance scores

3. **Azure Services**
   - Azure AI Search query latency
   - Azure OpenAI token usage
   - Cache hit rates

### Logging

**Structured logging with:**
- Request ID for tracing
- User ID for analytics
- Query text (if not sensitive)
- Retrieved document IDs
- Response generation time

### Alerts

- API error rate > 5%
- P95 latency > 5 seconds
- Azure service quota near limits
- Unusual query patterns (potential abuse)

---

## Future Enhancements

### Advanced RAG Techniques

1. **Query Expansion**
   - Generate multiple query variations
   - Search with all variations
   - Merge results

2. **Hypothetical Document Embeddings (HyDE)**
   - Generate hypothetical answer to query
   - Embed hypothetical answer
   - Search for similar real documents

3. **Graph RAG**
   - Extract entities and relationships
   - Build knowledge graph
   - Traverse graph for multi-hop reasoning

4. **Agentic RAG**
   - LLM decides which documents to search
   - Iterative refinement of query
   - Self-critique and improvement

### Production Features

- Multi-tenant isolation
- Custom embedding fine-tuning
- Incremental index updates
- A/B testing framework
- User feedback collection
