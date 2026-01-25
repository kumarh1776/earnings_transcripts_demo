# PRD: Earnings Transcript Insights MVP

## 1. Overview

### Problem

Analysts read dozens to thousands of earnings and research call transcripts each year. Important insights (business trends, financial signals, sentiment shifts) are:

- Time-consuming to extract manually
- Hard to compare quarter-over-quarter
- Not easily searchable across calls

### Goal

Build a lightweight system that:

- Ingests a local folder of earnings transcripts (PDFs)
- Generates clear, structured summaries suitable for email digests
- Allows analysts to ask natural-language questions across all transcripts
- Scales conceptually from 20 files → 1,000+ transcripts/year

This is an MVP, optimized for clarity and usability, not production hardening.

## 2. Target User

**Primary user:** Fundamental equity analyst

**Assumptions:**

- Comfortable running a single command
- Wants answers quickly
- Does not want to touch configs, embeddings, or prompts

## 3. Inputs & Constraints

### Inputs

**Local folder:**

- `./Research Transcripts/`
- ~20 earnings call PDF files (MVP)
- Each file is an earnings transcript (company + quarter)

### Constraints

- Local-only (no cloud infra)
- Simple CLI or minimal UI
- Minimal dependencies
- Clear outputs that can be emailed or pasted into Slack/Gmail

## 4. Core Features (MVP Only)

### Feature 1: Transcript Ingestion

**What it does**

- Reads all PDFs from `Research Transcripts/`
- Extracts clean text
- Stores structured transcript objects

**Why**

- Foundation for summarization and Q&A
- Demonstrates scalability to larger volumes

**Acceptance Criteria**

- One command loads all transcripts
- Errors on malformed PDFs do not crash the pipeline

### Feature 2: Quarterly Insight Summaries (Email-Ready)

**What it does**

Generates structured summaries across all transcripts:

- Business trends
- Financial trends
- End-market commentary
- Management sentiment

Outputs plain-English summaries designed to be pasted into email

**Example Output**

```
Weekly Earnings Digest – Q3 Highlights

Business Trends:
- Broad-based demand strength in AI infrastructure
- Slower recovery in consumer end markets

Financial Trends:
- Margin expansion driven by pricing discipline
- Capex guidance increased across semiconductor names

Sentiment:
- Management tone notably more confident vs last quarter
- Fewer macro-related hedges mentioned
```

**Acceptance Criteria**

- Summary is readable by a non-technical analyst
- Output fits in a Gmail email without editing

### Feature 3: Transcript Q&A Chatbot

**What it does**

Analyst can ask questions like:

- "What did management say about AI demand?"
- "Which companies mentioned margin pressure?"
- "How has sentiment changed vs last quarter?"

Uses transcripts as retrieval context

**Scope**

- Simple retrieval-augmented generation (RAG)
- No memory, no multi-turn reasoning required

**Acceptance Criteria**

- Questions return grounded answers
- Responses cite relevant transcript excerpts

## 5. Non-Goals (Explicitly Out of Scope)

- Fine-grained per-company dashboards
- Authentication or permissions
- Real-time ingestion
- Complex UI
- Human-in-the-loop annotation

## 6. System Architecture (Simple by Design)

```
Research Transcripts/
        ↓
PDF Loader
        ↓
Text Chunking
        ↓
Embeddings (local)
        ↓
Vector Store
        ↓
 ┌──────────────┬──────────────┐
 │ Summarizer   │ Q&A Chatbot  │
 └──────────────┴──────────────┘
```

## 7. Technical Design (Cursor-Friendly)

### Folder Structure
```
transcript_insights/
├── ingest.py          # Load PDFs, extract text
├── summarize.py       # Generate quarterly/email summaries
├── chat.py            # Ask questions over transcripts
├── prompts.py         # Centralized prompts
├── data/
│   ├── raw_text/
│   └── vector_store/
├── README.md
└── requirements.txt
```

### Core Libraries (Opinionated)

- `pypdf` or `pdfplumber` – PDF extraction
- `langchain` (light usage) or direct OpenAI SDK
- `faiss` or `chroma` – local vector store
- `tiktoken` – chunk sizing

## 8. Prompting Strategy

### Summarization Prompt (Example)
```
You are an equity research analyst.

Given the following earnings call transcripts, extract:
1. Business trends
2. Financial trends
3. End-market trends
4. Management sentiment

Write concise bullet points suitable for an internal email digest.
Avoid fluff. Focus on actionable insights.
```

### Q&A Prompt (Example)
```
Answer the analyst's question using only the provided transcript context.
If the answer is not present, say "Not discussed in the transcripts."
Cite relevant excerpts when possible.
```

## 9. User Experience

### Analyst Workflow

1. Drop PDFs into `Research Transcripts/`
2. Run:
   ```
   python ingest.py
   python summarize.py
   python chat.py
   ```
3. Copy summary into Gmail
4. Ask questions interactively

### Design Principle

**If an analyst can't use it in 5 minutes, it's too complex.**

## 10. Scaling Path (Conceptual, Not Built)

| MVP | Scaled System |
|-----|---------------|
| Local PDFs | SharePoint / OneDrive ingestion |
| Batch summaries | Rolling weekly digests |
| CLI | Web UI + Slack bot |
| Single analyst | Firm-wide knowledge base |
| 20 transcripts | 1,000+ per year |

## 11. Success Criteria

- Analyst can generate a useful digest in <5 minutes
- Chatbot answers real research questions accurately
- System handles 20 transcripts without manual tuning
- Clear path to scale without redesign

## 12. Why This Design Works for the Exercise

- Demonstrates practical research workflows
- Shows LLM + retrieval judgment
- Avoids over-engineering
- Mirrors how real funds would MVP internal tools
