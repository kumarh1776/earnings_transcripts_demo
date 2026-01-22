# Earnings Transcript Insights MVP

A lightweight system for extracting insights from earnings call transcripts. Designed for fundamental equity analysts who need quick summaries and Q&A capabilities over their research transcripts.

## Features

1. **Transcript Ingestion** - Automatically processes PDF transcripts from a local folder
2. **Quarterly Summaries** - Generates email-ready summaries across all transcripts
3. **Q&A Chatbot** - Ask natural language questions over all transcripts
4. **Automated Email Digests** - Detects new transcripts and emails summaries automatically

## Quick Start

### 1. Setup

```bash
# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp .env.example .env
# Edit .env with your Gmail credentials and OpenAI API key
```

**Gmail Setup:**
- Go to https://myaccount.google.com/apppasswords
- Generate an app password for "Mail"
- Add it to `.env` as `GMAIL_APP_PASSWORD`

**OpenAI Setup:**
- Get your API key from https://platform.openai.com/api-keys
- Add it to `.env` as `OPENAI_API_KEY`

### 2. Add Transcripts

The `Research Transcripts/` folder should contain your PDF transcripts. You can add more PDFs to this folder at any time.

Example structure:
```
Research Transcripts/
├── NVDA_Q3_2025.pdf
├── AAPL_Q4_2025.pdf
└── MSFT_Q1_2026.pdf
```

**Note:** The system will automatically extract company and quarter information from filenames. For best results, use formats like `COMPANY_Q1_2025.pdf` or `COMPANY-Q1-2025.pdf`.

### 3. Ingest Transcripts

**Option A: From project root (recommended)**
```bash
python run.py ingest
```

**Option B: From transcript_insights directory**
```bash
cd transcript_insights
python ingest.py
```

This will:
- Extract text from all PDFs
- Chunk and embed the text
- Store in a local vector database

### 4. Generate Summary

```bash
python run.py summarize
# or: cd transcript_insights && python summarize.py
```

Outputs a quarterly digest ready to copy into email.

### 5. Ask Questions

```bash
python run.py chat
# or: cd transcript_insights && python chat.py
```

Interactive Q&A over all transcripts. Example questions:
- "What did management say about AI demand?"
- "Which companies mentioned margin pressure?"
- "How has sentiment changed vs last quarter?"

### 6. Automated Email Digests (Optional)

To automatically email summaries when new transcripts are added:

**Process all new files:**
```bash
python run.py watcher
# or: cd transcript_insights && python watcher.py
```

**Process a specific file:**
```bash
python run.py watcher --file NVDA_Q3_2025.pdf
# For filenames with spaces, use quotes:
python run.py watcher --file "ON Q1 2025.pdf"
# or: cd transcript_insights && python watcher.py --file "ON Q1 2025.pdf"
```

**Process multiple specific files:**
```bash
python run.py watcher --files NVDA_Q3_2025.pdf AAPL_Q4_2025.pdf
# For filenames with spaces, use quotes:
python run.py watcher --files "ON Q1 2025.pdf" "TXN Q2 2025.pdf"
# or: cd transcript_insights && python watcher.py --files "ON Q1 2025.pdf" "TXN Q2 2025.pdf"
```

**Force reprocess (even if already processed):**
```bash
python run.py watcher --file NVDA_Q3_2025.pdf --force
```

This checks for new PDFs, processes them, and emails summaries. Run this periodically (e.g., via cron) or manually after adding new files.

## Project Structure

```
transcript_insights/
├── ingest.py          # Load PDFs, extract text, create embeddings
├── summarize.py       # Generate quarterly summaries
├── chat.py            # Interactive Q&A chatbot
├── watcher.py         # Detect new files and email summaries
├── emailer.py         # Gmail SMTP email sending
├── prompts.py         # Centralized prompt templates
└── data/
    ├── raw_text/      # Extracted text files
    ├── vector_store/  # ChromaDB vector store
    └── transcript_metadata.json
```

## Usage Examples

### Basic Workflow

```bash
# 1. Add PDFs to Research Transcripts/
# 2. Ingest
python run.py ingest

# 3. Generate summary
python run.py summarize

# 4. Ask questions
python run.py chat
```

### Automated Workflow

```bash
# After adding new PDFs, run watcher
python run.py watcher
# This will process new files and email summaries

# Or process specific files
python run.py watcher --file NVDA_Q3_2025.pdf
python run.py watcher --files FILE1.pdf FILE2.pdf
```

**Alternative:** You can also run scripts directly from the `transcript_insights/` directory:
```bash
cd transcript_insights
python ingest.py
python summarize.py
python chat.py
python watcher.py
```

## Configuration

All configuration is via environment variables in `.env`:

- `GMAIL_USER` - Your Gmail address
- `GMAIL_APP_PASSWORD` - Gmail app password
- `EMAIL_TO` - Recipient email (defaults to GMAIL_USER)
- `OPENAI_API_KEY` - OpenAI API key (required)

## Design Principles

- **Simple by design** - No complex configs or setup
- **Local-first** - All data stays on your machine
- **Email-ready output** - Summaries formatted for Gmail/Slack
- **Fail gracefully** - Errors don't crash the pipeline

## Scaling Path (Conceptual)

The MVP is designed to scale conceptually:

- **20 transcripts** → 1,000+ per year
- **Local PDFs** → SharePoint/OneDrive integration
- **CLI** → Web UI or Slack bot
- **Single analyst** → Firm-wide knowledge base

## Troubleshooting

**"No transcripts found"**
- Make sure `Research Transcripts/` folder exists and contains PDFs
- Run `ingest.py` first

**"Gmail credentials not configured"**
- Set up `.env` file with Gmail app password
- Email features are optional - other features work without it

**"OpenAI API error"**
- Check your API key in `.env`
- Ensure you have API credits

**Installation takes too long**
- The system uses FAISS (lightweight) instead of ChromaDB for faster installation
- If you still see slow builds, try: `pip install --only-binary :all: faiss-cpu`

## License

MIT
