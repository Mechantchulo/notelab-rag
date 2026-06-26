import os
import re
from pathlib import Path

from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_openai import ChatOpenAI, OpenAIEmbeddings

load_dotenv()

DOCS_DIR = "./docs"
CHROMA_DB_DIR = "./chroma-db"
EMBEDDING_MODEL = "text-embedding-3-small"
CHAT_MODEL = "gpt-4o-mini"
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200
RETRIEVAL_K = 12

UNIT_CODE_PATTERN = re.compile(r"\b([A-Z]{2,6}\s*\d{3,4})\b", re.IGNORECASE)


def has_openai_api_key() -> bool:
    return os.getenv("OPENAI_API_KEY") is not None


def get_embeddings() -> OpenAIEmbeddings:
    return OpenAIEmbeddings(model=EMBEDDING_MODEL)


def get_llm(*, streaming: bool = False) -> ChatOpenAI:
    return ChatOpenAI(model=CHAT_MODEL, temperature=0, streaming=streaming)


def get_vector_db(persist_directory: str = CHROMA_DB_DIR) -> Chroma:
    return Chroma(
        persist_directory=persist_directory,
        embedding_function=get_embeddings(),
    )


def extract_unit_code(text: str) -> str | None:
    match = UNIT_CODE_PATTERN.search(text)
    if not match:
        return None
    return " ".join(match.group(1).upper().split())


def enrich_document_metadata(doc) -> None:
    source = doc.metadata.get("source", "")
    path = Path(source)
    doc.metadata["filename"] = path.name

    unit_code = None
    for part in reversed(path.parts):
        unit_code = extract_unit_code(part)
        if unit_code:
            break
    if not unit_code:
        unit_code = extract_unit_code(path.name)

    if unit_code:
        doc.metadata["unit_code"] = unit_code
