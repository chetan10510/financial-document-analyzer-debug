#  Financial Document Analyzer — Debug Assignment

##  Project Overview

The **Financial Document Analyzer** is an AI-powered system that analyzes corporate financial reports and generates investment insights using multi-agent reasoning powered by **CrewAI**.

The system allows users to upload financial PDFs (earnings reports, annual filings, etc.) and receive automated analysis including:

* Financial performance insights
* Investment recommendations
* Risk assessment
* Market outlook summaries

This submission focuses on **debugging, stabilizing, and optimizing** an intentionally broken AI system.

---

##  Assignment Objective

The provided codebase contained two categories of issues:

1. **Deterministic Bugs** — runtime failures preventing execution.
2. **Inefficient Prompts & Architecture** — causing hallucinations, token overflows, and unstable agent behavior.

The goal was to make the system **fully functional, stable, and production-safe**.

---

##  Bugs Identified & Fixes Implemented

### 1️. CrewAI Tool Validation Failure

**Problem**

* Custom tool was not implemented using CrewAI’s required `BaseTool`.
* Agents failed during initialization.

**Fix**

* Implemented proper CrewAI tool interface.
* Added Pydantic `args_schema`.

```python
class FinancialDocumentTool(BaseTool):
```

---

### 2️. Invalid Tool Input from LLM

**Problem**
The agent passed malformed inputs like:

```json
{"path": {"description": "...", "type": "Any"}}
```

instead of a string path.

**Fix**
Added a normalization layer:

```python
def _normalize_path(self, path):
```

This safely converts incorrect inputs into valid file paths.

---

### 3️. Uploaded File Not Accessible to Tool

**Problem**
Uploaded PDFs were saved dynamically, but the tool always read a static file.

**Fix**
Introduced shared global state:

```python
CURRENT_FILE_PATH
```

FastAPI updates this value before agent execution.

---

### 4️. OpenAI Quota & Provider Errors

**Problem**

* OpenAI quota exceeded.
* Deprecated model usage caused runtime failures.

**Fix**
Migrated to **Groq via LiteLLM**:

```python
model="groq/llama-3.1-8b-instant"
```

---

### 5️. 413 Payload Too Large (Critical Production Bug)

**Problem**
Full financial PDFs exceeded LLM token limits causing API failure.

**Fix — Intelligent Document Compression**

* Character limit enforcement
* Financial keyword filtering
* Structured extraction of important signals

Result:
 ~80% token reduction
 Stable inference

---

### 6️. Agent Execution Loop Failures

**Problem**
Agents exceeded iterations or crashed due to malformed tool responses.

**Fix**

* Added safe exception handling
* Reduced token usage
* Controlled iteration limits

---

## Prompt Optimization Improvements

Original prompts were intentionally inefficient:

| Issue                      | Impact           |
| -------------------------- | ---------------- |
| Contradictory instructions | Agent confusion  |
| Random URL generation      | Token waste      |
| No structure               | Unstable outputs |
| Imagination-based analysis | Hallucinations   |

### Improvements (without changing personality)

* Structured task objectives
* Tool-first reasoning
* Focused financial analysis
* Reduced unnecessary token usage

Result:
 Faster responses
 Lower token consumption
 More consistent outputs

---

##  System Architecture

```
FastAPI API
     ↓
CrewAI Agents
     ↓
Financial Document Tool (PDF Processor)
     ↓
Groq LLM (via LiteLLM)
```

---

##  Installation & Setup

### 1️. Clone Repository

```bash
git clone <your-repo-link>
cd financial-document-analyzer
```

---

### 2️. Install Dependencies

```bash
pip install -r requirements.txt
```

---

### 3️. Environment Variables

Create a `.env` file:

```
GROQ_API_KEY=your_groq_api_key
```

(Optional)

```
SERPER_API_KEY=your_search_key
```

---

### 4️. Add Sample Financial Document

Download Tesla Q2 2025 financial update:

[https://www.tesla.com/sites/default/files/downloads/TSLA-Q2-2025-Update.pdf](https://www.tesla.com/sites/default/files/downloads/TSLA-Q2-2025-Update.pdf)

Save as:

```
data/sample.pdf
```

OR upload via API.

---

### 5️. Run Server

```bash
uvicorn main:app --reload
```

API available at:

```
http://127.0.0.1:8000/docs
```

---

## API Documentation

### POST `/analyze`

Upload a financial document for analysis.

#### Request

* `file` → PDF document
* `query` → optional analysis instruction

#### Example Response

```json
{
  "status": "success",
  "analysis": "AI-generated investment insights...",
  "file_processed": "tesla_q2.pdf"
}
```

---

## Expected Features (Now Working)

* ✔ Upload financial PDFs
* ✔ AI financial analysis
* ✔ Investment recommendations
* ✔ Risk insights
* ✔ Market outlook generation
* ✔ Token-safe document processing
* ✔ Stable agent execution

---

## Engineering Improvements Added

* Token-safe LLM pipeline
* Robust tool input handling
* Provider-agnostic LLM configuration
* Fault-tolerant agent execution
* Optimized prompt efficiency

---

## Bonus Improvements (Design Ready)

Future upgrades supported by current architecture:

* Queue worker system (Redis / Celery) for concurrent processing
* Database integration for storing analysis history
* Multi-agent specialization pipeline
* Streaming responses

---

## Testing

1. Open Swagger UI:

```
/docs
```

2. Upload a financial PDF.
3. Submit analysis request.
4. Verify generated investment insights.

---

## Key Learnings

This project demonstrates:

* Debugging LLM agent systems
* Token engineering for production AI
* CrewAI tool architecture
* Prompt efficiency optimization
* Real-world GenAI backend engineering

---

##  Author

**Chetan**
AI Internship Debug Challenge Submission

---
