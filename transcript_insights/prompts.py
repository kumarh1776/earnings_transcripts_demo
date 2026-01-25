"""
Centralized prompt templates for summarization and Q&A.
"""

SUMMARIZATION_PROMPT = """You are an equity research analyst.

Given the following earnings call transcripts, extract and summarize:
1. Business trends (demand patterns, product launches, market dynamics)
2. Financial trends (margins, revenue growth, guidance changes)
3. End-market commentary (customer segments, geographic trends)
4. Management sentiment (tone, confidence level, macro concerns)

Write concise bullet points suitable for an internal email digest.
Avoid fluff. Focus on actionable insights that would be useful to an analyst.

Transcripts:
{transcripts}

Provide your summary in the following format:

Business Trends:
- [trend 1]
- [trend 2]

Financial Trends:
- [trend 1]
- [trend 2]

End Markets:
- [commentary 1]
- [commentary 2]

Management Sentiment:
- [observation 1]
- [observation 2]
"""

SINGLE_TRANSCRIPT_SUMMARY_PROMPT = """You are an equity research analyst.

Given the following earnings call transcript, extract key insights:

Company: {company}
Quarter: {quarter}

Transcript:
{transcript}

Provide a structured summary in the following format:

Key Business Trends:
- [trend 1]
- [trend 2]

Financial Highlights:
- [highlight 1]
- [highlight 2]

End Markets:
- [market 1]
- [market 2]

Management Sentiment:
- [observation 1]
- [observation 2]
"""

QA_PROMPT = """You are an equity research analyst assistant.

Answer the analyst's question using only the provided transcript excerpts.
If the answer is not present in the context, say "Not discussed in the transcripts."
When possible, cite relevant excerpts or mention which companies/quarters discussed the topic.

Question: {question}

Relevant Transcript Excerpts:
{context}

Answer:"""
