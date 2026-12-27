# FinBase Customer Support Assistant (RAG)

Answers customer questions from six FinBase policy PDFs, shows the sources, and declines when the answer isn't there.

## Architecture
```mermaid
flowchart LR
 PDFs-->Clean-->Chunks-->MiniLM-->Chroma
 Question-->Rewrite-->Hybrid[Vector + BM25, RRF]-->Gemini-->Answer[Answer + citations]
 Chroma-->Hybrid
```

## Stack
FastAPI, React (Vite), ChromaDB, all-MiniLM-L6-v2, BM25, Gemini.

## Design choices
- **Chunking:** section and FAQ aware, 700 characters with 100 overlap. Each chunk keeps source, page, section and category.
- **Embeddings:** all-MiniLM-L6-v2 through Chroma's ONNX embedder. It is small and free, and needs no PyTorch.
- **Retrieval:** vector and BM25 results merged with Reciprocal Rank Fusion. The PDFs repeat FAQs many times, so policy sections are ranked separately (top 5) and only 3 distinct FAQs are added.
- **Follow-ups:** recent turns are used to rewrite the question, then retrieval runs again.
- **Grounding:** temperature 0, context-only prompt, citations built from chunk metadata, and a fixed "not found" reply.

## Run locally
Backend:
```
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
uvicorn app.main:app --reload
```
Frontend: `cd frontend`, `npm install`, `npm run dev`.

## Environment variables
| Name | Purpose |
|---|---|
| `LLM_API_KEY` | Gemini API key (required) |
| `LLM_MODEL` | Gemini model name, for example `gemini-3.5-flash-lite` |

## API
`POST /api/chat` with `{"question": "...", "history": []}` returns `answer`, `sources` and `grounded`. Interactive docs are at `/docs`.

## Evaluation
Run `python evaluate.py` (retrieval) or `python evaluate.py --answers` (end to end), from `backend/`.

20 questions: 17 answerable and 3 unanswerable.

| Metric | Result |
|---|---|
| Hit rate@K (document level) | 1.00 |
| MRR (document level) | 1.00 |
| Precision (document level) | 0.88 |
| Answer keyword match | 12/12 |
| Correct PDF cited | 17/17 |
| Unanswerable questions refused | 3/3 |

These numbers have limits. The set is small and was used while improving the system. Retrieval is scored by document, not section. Answer checking is a keyword match on 12 questions, so it does not measure full correctness or groundedness.

## Challenges
- Repeated FAQs pushed the official policy section out of the top results.
- FAQ headings (`Q001:`) were first missed by the chunker, which split answers apart.
- The rupee symbol did not extract correctly from the PDFs.
- Loan FAQs cite "Section 4.2" for foreclosure, but the rule is in Section 6.2.

## Deploy
Render: New Web Service, Docker runtime, set `LLM_API_KEY` and `LLM_MODEL`.

## Limitations and future work
No reranker, no special table extraction, and the distance threshold needs tuning. Chat history lives in the browser. A larger, section-level evaluation set is the next step.
