# AI Assessment — Intelligent Query Router

An AI system that decides **how** to answer, not just **what** to answer. Built with **LangGraph + LLM + SOLID principles**, following a production-grade agent architecture.

---

## 🏗️ System Architecture

```mermaid
flowchart TD
    A[👤 User Query] --> B[InputGuardrailNode]
    
    B -->|Blocked| BLOCK[Response: Blocked Message]
    B -->|Pass| C[RouterNode]
    
    C -->|Stage 1: Regex Rules| C
    C -->|Stage 2: LLM Fallback| C
    
    C -->|FACT_FROM_DOCS| D[RAGRetrieverNode]
    C -->|STRUCTURED_DATA| E[ToolExecutorNode]
    C -->|SMALL_TALK| F[SmallTalkNode]
    C -->|OUT_OF_SCOPE| G[RefusalNode]
    
    D --> H[GroundednessCheckerNode]
    H --> I[ResponseBuilderNode]
    E --> I
    F --> I
    G --> I
    BLOCK --> I
    
    I --> J[📤 Structured Response]
    J --> K[ObservabilityService]
    K --> L[(Logs + Feedback)]

    style A fill:#e1f5fe
    style J fill:#c8e6c9
    style BLOCK fill:#ffcdd2
    style C fill:#fff9c4
    style D fill:#e3f2fd
    style H fill:#fce4ec
```

---

## 🔀 Routing Logic

### Hybrid Router: Rules + LLM

| Stage | Method | Latency | API Cost |
|-------|--------|---------|----------|
| **Stage 1** | Regex pattern matching | <1ms | $0 |
| **Stage 2** | LLM classification | ~500ms | Per-token |

### Stage 1: Rule-Based Patterns

| Pattern Type | Examples | Route |
|--------------|----------|-------|
| Greetings | "hi", "hello", "thanks" | `SMALL_TALK` |
| Lead/CRM | "LEAD-001", "lead status" | `STRUCTURED_DATA` |
| Pricing | "pricing", "enterprise plan" | `STRUCTURED_DATA` |
| Travel | "trip policy", "travel to Japan" | `STRUCTURED_DATA` |
| Off-topic | "write code", "weather" | `OUT_OF_SCOPE` |

### Stage 2: LLM Classification
- **Trigger:** Only when no regex pattern matches
- **Model:** Configurable (Azure OpenAI / OpenAI / etc.)
- **Output:** `{ route, confidence, reasoning }`
- **Temperature:** 0.0 for deterministic classification

> 💡 A query like "hello" never hits the vector DB — handled by regex in <1ms

---

## 🛠️ Tools (Function Calling)

| Tool | Input Schema | Description |
|------|--------------|-------------|
| `get_lead_status` | `{ lead_id: string }` | CRM lead lookup |
| `get_pricing` | `{ plan: string }` | Pricing info (starter/professional/enterprise) |
| `fetch_trip_policy` | `{ destination: string }` | Company travel policy |

### Security Constraints
- ✅ **Allow-list only:** Unregistered tools cannot execute
- ✅ **Pydantic validation:** Strict input schema enforcement
- ✅ **LLM-controlled:** Tool selection via structured prompts

---

## 🛡️ Guardrails (4 Non-Prompt Guardrails)

| # | Guardrail | Type | Action |
|---|-----------|------|--------|
| 1 | Blocked Topic Filter | Hard refusal | Rejects dangerous keywords |
| 2 | Input Length Limit | Token budget | Max 500 characters |
| 3 | Confidence Threshold | Retrieval quality | Rejects if relevance < 0.4 |
| 4 | Output Schema Validation | Structure check | Validates response format |

---

## ⚠️ Failure Modes & Mitigations

| Failure Mode | Detection | Mitigation |
|--------------|-----------|------------|
| **RAG retrieves irrelevant chunks** | Low relevance scores | Confidence threshold guardrail |
| **Answer not grounded in context** | Groundedness check = false | Returns "insufficient information" |
| **LLM router misclassifies** | Hard to detect real-time | Rule-based pre-filter + feedback |
| **Tool called with bad arguments** | Pydantic validation failure | Error response, no execution |
| **Unauthorized tool invocation** | Allow-list check | Only registered tools run |
| **Prompt injection** | Blocked topics + length limit | Keywords blocked, length capped |
| **LLM API failure** | Exception handling | Graceful fallback to rules |

---

## 📊 Observability

### Structured Logs
```json
{
  "timestamp": "2025-01-20T10:30:00Z",
  "request_id": "abc123",
  "query": "What is TechCorp's revenue?",
  "route": "FACT_FROM_DOCS",
  "tools_used": [],
  "chunks_retrieved": 3,
  "confidence": 0.87,
  "groundedness_check": true
}
```

### Feedback Loop
- **👍 / 👎** stored in `feedback/feedback.json`
- **Stats endpoint:** Satisfaction rate analytics

**How feedback improves the system:**
1. Misrouted queries → Tune routing rules
2. Bad RAG answers → Improve document chunks
3. Tool errors → Fix argument parsing
4. False refusals → Adjust guardrail thresholds

---

## 🚀 Quick Start

### 1. Backend
```bash
cd backend
pip install -r requirements.txt
cp .env.example .env  # Configure your LLM API keys
python main.py
```
📍 Backend: `http://localhost:8000`

### 2. Frontend
```bash
cd frontend
python -m http.server 3000
```
📍 Frontend: `http://localhost:3000`

### 3. API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/query` | POST | Main query endpoint |
| `/feedback` | POST | Submit 👍/👎 |
| `/feedback/stats` | GET | Feedback statistics |
| `/health` | GET | Health check |

---

## 🧰 Tech Stack

| Component | Technology |
|-----------|------------|
| Orchestration | LangGraph (StateGraph) |
| LLM | Azure OpenAI (configurable) |
| Vector Store | ChromaDB (in-memory) |
| Backend | FastAPI + Pydantic |
| Frontend | Vanilla HTML/CSS/JS |

---

## 📁 Project Structure

```
AI_Assessment/
├── backend/
│   ├── main.py                    # FastAPI entry point
│   ├── requirements.txt
│   ├── .env.example
│   ├── app/
│   │   ├── config.py              # Settings (API keys, thresholds)
│   │   ├── abstractions/          # Base classes
│   │   ├── models/                # Request/Response schemas
│   │   ├── guardrails/            # Input/Output guardrails
│   │   ├── services/              # LLM, RAG, Logging, Feedback
│   │   └── agents/
│   │       └── query_orchestrator/
│   │           ├── graph.py       # LangGraph StateGraph
│   │           ├── nodes/         # 8 pipeline nodes
│   │           ├── prompts/       # LLM prompt templates
│   │           ├── tools/         # Function calling tools
│   │           └── schemas/       # Routing patterns, tool schemas
│   └── data/documents/            # Knowledge base (4 docs)
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── script.js
└── README.md
```

---

## 📝 Design Decisions

1. **Hybrid Routing:** Regex-first reduces LLM API calls by ~70%
2. **Groundedness Check:** Prevents hallucinated answers
3. **Tool Allow-listing:** Security against arbitrary code execution
4. **Structured Logging:** Easy debugging and analytics
5. **Feedback Storage:** Enables continuous improvement
