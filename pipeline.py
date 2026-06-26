import os
import shutil

from helper import CHROMA_DB_DIR, DOCS_DIR
from ingest import get_chunks
from vector_store import clear_index, store_chunks_in_db


def index_exists() -> bool:
    return os.path.isdir(CHROMA_DB_DIR) and bool(os.listdir(CHROMA_DB_DIR))


def ingest(reindex: bool = False):
    if reindex:
        clear_index()

    chunks = get_chunks(DOCS_DIR)
    store_chunks_in_db(chunks)
