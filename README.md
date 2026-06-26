# Academic Notebook

[![Python](https://img.shields.io/badge/Python-3.13-blue.svg)](https://www.python.org/)
[![LangChain](https://img.shields.io/badge/LangChain-1.x-green.svg)](https://www.langchain.com/)
[![Streamlit](https://img.shields.io/badge/UI-Streamlit-FF4B4B.svg)](https://streamlit.io/)
[![ChromaDB](https://img.shields.io/badge/Vector%20Store-ChromaDB-orange.svg)](https://www.trychroma.com/)

A **local-first academic RAG notebook** that turns your semester lecture PDFs into a private study companion. Upload notes, index them once, then chat with grounded answers, page-level citations, explanation vibes, and auto-generated study packs.

Built for students who want **NotebookLM-style workflows** on their own laptop — with unit-aware retrieval so answers from COMP 371 do not leak into ACMP 381.

---

## What makes this different

| Feature | What it does |
|---------|----------------|
| **Self-querying retrieval** | Understands unit codes (`ACMP 381`, `COMP 371`) and filters search before answering |
| **Source toggles** | Choose exactly which PDFs the AI can see per session |
| **Page-level citations** | Shows filename, page number, excerpt, and PDF preview |
| **Explanation vibes** | Same notes, different teaching styles (ELI5, exam mode, donkey mode, custom) |
| **Study pack generator** | One-click revision pack per unit: summary, glossary, practice questions |
| **Local index** | Embeddings stored in `./chroma-db` — no re-uploading PDFs every question |
| **Bring your own LLM** | Defaults to OpenAI, but works with Ollama and other open-source models |

---

## Quick start

```bash
git clone https://github.com/<your-username>/academic-notebook.git
cd academic-notebook

python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

pip install -r requirements.txt

# Create .env with your API key (see below)
echo "OPENAI_API_KEY=sk-your-key" > .env

# Add PDFs to ./docs/, then launch the UI
streamlit run app.py
```

In the app: **Build index** (first time) or **Rebuild** (after adding PDFs), then start chatting.

---

## Screenshots workflow

```
???????????????????????????????????????????????????????????????????
?  Academic Notebook          [Explanation vibe ?]  [Dark mode]   ?
???????????????????????????????????????????????????????????????????
?  SOURCES         ?  [ Chat ]  [ Study packs ]                   ?
?  Upload PDFs     ?                                              ?
?  ? ACMP 381.pdf  ?  You: What is ACMP 381 about?                ?
?  ? COMP 371.pdf  ?                                              ?
?  [Build index]   ?  AI: ...                                     ?
?  [Rebuild]       ?      Sources & page citations ?              ?
???????????????????????????????????????????????????????????????????
```

---

## Installation

### Prerequisites

- **Python 3.13+**
- **OpenAI API key** (default setup) — or swap to a local/open-source LLM (see [Bring your own LLM](#bring-your-own-llm))
- Lecture PDFs (`.pdf`)

### 1. Clone and set up the environment

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Configure environment variables

Create a `.env` file in the project root:

```env
OPENAI_API_KEY=sk-your-openai-api-key-here
```

> **Security:** Never commit `.env` or `chroma-db/`. Add both to `.gitignore`.

### 3. Add your lecture PDFs

Place files under `./docs/` (nested folders are supported):

```
docs/
??? SEM 1/
    ??? ACMP 381/
    ?   ??? ACMP 381 E- COMMERCE E-Content.pdf
    ??? COMP 371/
    ?   ??? COMP 371 Topic One Notes.pdf
    ??? COMP 381/
        ??? Course Outline - COMP 381.pdf
```

The ingest pipeline auto-extracts `unit_code` from folder and file names.

---

## How to run

### Option A — Streamlit UI (recommended)

```bash
streamlit run app.py
```

Or:

```bash
python main.py --ui
```

Opens a browser at `http://localhost:8501`.

### Option B — Terminal CLI

```bash
# Index (if needed) + interactive chat in the terminal
python main.py

# Force a full re-index before chatting
python main.py --reindex
```

---

## Indexing and rebuilding

Indexing loads PDFs, chunks them, embeds them, and saves vectors to `./chroma-db/`.

| Action | When to use | How (UI) | How (CLI) |
|--------|-------------|----------|-----------|
| **Build index** | First time, no index exists | Click **Build index** | `python main.py` (auto-builds if missing) |
| **Rebuild** | Added/removed/updated PDFs | Click **Rebuild** | `python main.py --reindex` |

### UI workflow

1. Upload PDFs in the left panel (optional if already in `./docs/`)
2. Click **Save uploads**
3. Click **Build index** (first time) or **Rebuild** (after changes)
4. Wait for **Indexed ?**
5. Chat or generate study packs

### What happens under the hood

```
PDFs in ./docs/
    ? ingest.py (load, sanitize, chunk)
    ? vector_store.py (embed + persist)
    ? ./chroma-db/
```

**Rule of thumb:** Build once, then **Rebuild** whenever your PDFs change or answers feel stale.

---

## Using the app

### Chat

1. Select an **Explanation vibe** from the header dropdown
2. Toggle which PDFs are active in the **Sources** panel (checkboxes)
3. Type a question in the chat box
4. Read the streamed answer with:
   - Vibe badge (e.g. "Answered in ELI5 mode")
   - Source chips
   - Expandable **page citations** with excerpts and PDF preview

**Example questions:**

- `What is ACMP 381 about?`
- `Explain the transport layer from COMP 371`
- `What does the course outline say about the practical assignment?`

### Explanation vibes

| Vibe | Best for |
|------|----------|
| **Default** | Balanced academic summaries |
| **ELI5** | Simple explanations with analogies |
| **Exam crammer** | Bullet-point revision |
| **Mock exam** | Likely exam questions from your notes |
| **Assignment helper** | Coursework, practicals, deliverables |
| **Unit compare** | Comparing concepts across units |
| **Active recall** | Quiz-style drills and self-tests |
| **Deep dive** | Technical detail and precise terms |
| **Study buddy** | Friendly, encouraging tone |
| **Explain like a donkey** | Funny, memorable explanations |
| **Custom** | Write your own teaching style (up to 400 chars) |

### Study packs

1. Open the **Study packs** tab
2. Select a unit (e.g. `ACMP 381`)
3. Click **Generate pack for …**
4. Download the result as Markdown

Each pack includes:

- Unit summary
- Key terms glossary
- Core concepts
- 5 practice questions
- Revision checklist

### Source toggles

- **Select all / Clear all** — quick control over active sources
- Only checked PDFs are used for retrieval
- Useful when you want to focus on one unit's notes without others polluting context

### Dark / light mode

Toggle with the moon/sun button in the top-right header.

---

## Bring your own LLM

The project **defaults to OpenAI** (`gpt-4o-mini` for chat, `text-embedding-3-small` for embeddings) via `helper.py`. You are not locked in — swap to **any LangChain-compatible model**, including open-source ones running locally.

All model configuration lives in one place:

```python
# helper.py
EMBEDDING_MODEL = "text-embedding-3-small"
CHAT_MODEL = "gpt-4o-mini"
```

### Option 1 — Ollama (local, open-source)

Install [Ollama](https://ollama.com/), pull a model, then update `helper.py`:

```bash
ollama pull llama3.2
ollama pull nomic-embed-text
```

```python
from langchain_ollama import ChatOllama, OllamaEmbeddings

def get_embeddings():
    return OllamaEmbeddings(model="nomic-embed-text")

def get_llm(*, streaming: bool = False):
    return ChatOllama(model="llama3.2", temperature=0)
```

```bash
pip install langchain-ollama
```

After switching embeddings, run **Rebuild** to re-index your PDFs.

### Option 2 — OpenAI-compatible APIs (Groq, Together, local vLLM)

Any server that exposes an OpenAI-compatible `/v1` API works:

```python
from langchain_openai import ChatOpenAI, OpenAIEmbeddings

def get_llm(*, streaming: bool = False):
    return ChatOpenAI(
        model="llama-3.1-70b-versatile",
        temperature=0,
        streaming=streaming,
        base_url="https://api.groq.com/openai/v1",
        api_key=os.getenv("GROQ_API_KEY"),
    )
```

### Option 3 — HuggingFace (local embeddings + models)

```python
from langchain_huggingface import HuggingFaceEmbeddings, ChatHuggingFace, HuggingFacePipeline

def get_embeddings():
    return HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
```

```bash
pip install langchain-huggingface sentence-transformers
```

### Important notes when swapping models

| Component | File | Must re-index after change? |
|-----------|------|----------------------------|
| **Embeddings** | `helper.py` ? `get_embeddings()` | **Yes** — run Rebuild |
| **Chat LLM** | `helper.py` ? `get_llm()` | No — takes effect immediately |
| **API key check** | `helper.py` ? `has_openai_api_key()` | Update if not using OpenAI |

For fully offline use: run **both** chat and embeddings locally (e.g. Ollama for both). The UI and retrieval logic stay the same.

---

## Project structure

```
langchain/
??? app.py               # Streamlit UI (chat, study packs, themes, source toggles)
??? main.py              # CLI entry point (--ui, --reindex)
??? helper.py            # Config, embeddings, LLM, paths (swap models here)
??? ingest.py            # PDF loading, UTF-8 sanitization, chunking
??? vector_store.py      # ChromaDB persistence
??? pipeline.py          # Index / reindex orchestration
??? retriever_engine.py  # Self-query retriever, citations, source filtering
??? query_engine.py      # Chat + study pack generation chains
??? personas.py          # Explanation vibe definitions
??? requirements.txt
??? .env                 # Your API keys (create locally)
??? docs/                # Your lecture PDFs
??? chroma-db/           # Local vector index (generated)
```

### Module responsibilities

| Module | Role |
|--------|------|
| `ingest.py` | Load PDFs recursively, clean dirty Unicode, split into chunks, enrich metadata |
| `vector_store.py` | Embed chunks and persist to ChromaDB |
| `retriever_engine.py` | Self-query retrieval, unit/filename filters, fallback search, citations |
| `query_engine.py` | Answer streaming, persona injection, study pack generation |
| `personas.py` | Teaching style prompts (ELI5, mock exam, donkey, custom, etc.) |
| `app.py` | NotebookLM-style UI |

---

## Architecture

```mermaid
flowchart TB
    subgraph ingest [Ingestion]
        PDF[docs/*.pdf] --> ING[ingest.py]
        ING --> CHK[Chunks + metadata\nfilename, unit_code]
    end

    subgraph store [Indexing]
        CHK --> EMB[OpenAI / your embeddings]
        EMB --> DB[(chroma-db)]
    end

    subgraph query [Query time]
        Q[User question] --> RET[SelfQueryRetriever]
        RET --> FIL[Metadata filter\nunit_code / filename]
        FIL --> DB
        DB --> CTX[Retrieved chunks]
        CTX --> VIBE[Persona prompt]
        VIBE --> LLM[Your LLM]
        LLM --> OUT[Streamed answer + citations]
    end
```

### Retrieval highlights

- **SelfQueryRetriever** builds structured filters from natural language
- **`unit_code` and `filename` metadata** for precise academic scoping
- **`k=12`** retrieval with original-query embedding search
- **Fallback** to plain similarity search if structured query returns nothing
- **Source toggle filter** limits retrieval to user-selected PDFs

---

## Configuration reference

| Setting | Default | Location |
|---------|---------|----------|
| Chunk size | `1000` | `helper.py` |
| Chunk overlap | `200` | `helper.py` |
| Retrieval `k` | `12` | `helper.py` |
| Chat model | `gpt-4o-mini` | `helper.py` |
| Embedding model | `text-embedding-3-small` | `helper.py` |
| Docs directory | `./docs` | `helper.py` |
| Index directory | `./chroma-db` | `helper.py` |
| LLM temperature | `0` | `helper.py` |

---

## Troubleshooting

| Problem | Fix |
|---------|-----|
| `OPENAI_API_KEY not found` | Create `.env` in project root with your key |
| `Cannot import lark` | `pip install lark` |
| `cannot import stream_study_pack` | Clear cache: `find . -name __pycache__ -not -path './venv/*' -exec rm -rf {} +` then restart |
| App says **Not indexed** | Click **Build index** or **Rebuild** |
| Weak / wrong answers | **Rebuild** index; ensure correct PDFs are toggled on |
| Study pack empty for a unit | **Rebuild** (needs `unit_code` metadata); check PDF folder names |
| No sources selected warning | Enable at least one PDF checkbox in the Sources panel |
| Unicode / encoding errors in app | Ensure `app.py` is saved as UTF-8 |
| Switched embedding model | Always **Rebuild** after changing `get_embeddings()` |

---

## Dependencies

```
python-dotenv
streamlit
langchain / langchain-classic / langchain-community / langchain-chroma / langchain-openai
openai
lark
pypdf
```

For Ollama or HuggingFace, install the relevant `langchain-*` integration package separately.

---

## Roadmap

- [ ] Hybrid search (BM25 + vector)
- [ ] Cross-encoder re-ranking
- [ ] Incremental indexing (add PDFs without full rebuild)
- [ ] Conversation memory with query rewriting
- [ ] Docker one-command setup
- [ ] Native Ollama provider toggle in the UI

---

## License

Provided for educational and portfolio use. Lecture PDF content remains the intellectual property of the respective institutions and authors.

---

## Author

Built as a production-oriented academic RAG system: metadata-aware retrieval, persona-driven explanations, local persistence, and a student-first UI — with the flexibility to run on OpenAI or your own open-source models.
