# Dr. X Research Assistant

A local, privacy-friendly document assistant built with Streamlit, LangChain, and Ollama. Upload documents (`.pdf`, `.docx`, `.xlsx`, `.csv`, `.txt`) and interact with them through a chat interface that automatically routes each request to one of three tools:

- **Summarization** — chunk-by-chunk summaries of the uploaded document, scored with ROUGE against the source text.
- **Translation** — structure-preserving translation of the original file (PDF text blocks are overlaid in place, DOCX paragraphs, Excel/CSV cells) via Google Translate (`deep-translator`).
- **Question answering (RAG)** — retrieval-augmented answers over the document using Qdrant (in-memory) with Ollama embeddings.

Everything LLM-related runs locally against an Ollama server; no LLM API key is required. Translation is the one feature that calls an external service (Google Translate).

## How it works

1. Uploaded files are saved to `temp/` and loaded with format-specific LangChain loaders (`helper/read_file.py`).
2. Text is split into ~1000-token chunks with 300-token overlap using tiktoken-based length counting (`helper/process_file.py`).
3. Chunks are embedded with `nomic-embed-text` and stored in an in-memory Qdrant collection (`helper/vector_store.py`).
4. Each chat message is classified by the LLM into `summarize`, `translate`, or `qa` (`detect_intent` in `main.py`) and dispatched to the matching pipeline.
5. QA retrieves chunks above a 0.8 similarity threshold and answers from that context plus chat history; token usage and throughput are logged per task.

## Project structure

```
├── frontend.py          # Streamlit UI: upload, chat loop, intent dispatch
├── main.py              # LLM client, intent detection, summarize/translate/QA pipelines
├── actions/
│   ├── summary.py       # ROUGE-based summary evaluation
│   └── translate.py     # StructuredFileTranslator (PDF/DOCX/XLSX/CSV/TXT)
├── helper/
│   ├── read_file.py     # Format-specific document loaders
│   ├── process_file.py  # Token-aware recursive text splitting
│   └── vector_store.py  # Qdrant in-memory vector store + Ollama embeddings
├── docs/                # Project documentation (.docx)
├── samples/             # Sample input PDF and a translated-PDF output example
└── requirements.txt
```

## Prerequisites

- Python 3.10+
- [Ollama](https://ollama.com/) installed and running locally
- Internet access only for the translation feature

Pull the models used by default:

```bash
ollama serve            # if not already running
ollama pull llama3.2:3b
ollama pull nomic-embed-text
```

## Installation

```bash
git clone <repository-url>
cd Dr.-X-Reasearch-Assistant

python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate

pip install --use-deprecated=legacy-resolver -r requirements.txt
```

Note: `requirements.txt` is a full environment freeze (it pins some packages not strictly required by this app, e.g. torch/CUDA wheels pulled in by `unstructured`), which is why the legacy resolver flag is used.

## Configuration

All settings are optional environment variables with local defaults (see `.env.example`):

| Variable | Default | Purpose |
|---|---|---|
| `OLLAMA_BASE_URL` | `http://localhost:11434` | Ollama server URL |
| `OLLAMA_MODEL` | `llama3.2:3b` | Chat/completion model |
| `EMBEDDING_MODEL` | `nomic-embed-text:latest` | Embedding model |

No API keys are needed; the `api_key="ollama"` value in the code is a placeholder required by the OpenAI client when talking to Ollama's OpenAI-compatible endpoint.

## Running

```bash
streamlit run frontend.py
```

Open `http://localhost:8501`, upload one or more documents, click **Process**, then chat:

- "Summarize this document"
- "Translate this document to arabic" (translated file is written next to the upload in `temp/`)
- Any question about the document content

A sample input PDF and an example translated output are in `samples/`.

## Known limitations

- The vector store is in-memory and rebuilt per session; nothing persists between runs.
- Summarization calls the LLM once per chunk, so large documents are slow; the reported token count covers only the last chunk.
- Translation depends on the free Google Translate backend of `deep-translator` (rate limits apply) and requires internet access.
- When several files are uploaded, translation and summarization operate on the most recently processed file only; QA searches across all of them.
- Intent detection is LLM-based and can occasionally misroute a query.
- `requirements.txt` is an environment freeze rather than a minimal dependency list; installation was not re-verified end-to-end during the latest cleanup (syntax checks only).

## Status

Personal project (built 2025). Functional as described above against a local Ollama instance; maintained on a best-effort basis.
