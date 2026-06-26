import os
import shutil

from langchain_chroma import Chroma

from helper import CHROMA_DB_DIR, get_embeddings


def clear_index(persist_directory: str = CHROMA_DB_DIR) -> None:
    if os.path.isdir(persist_directory):
        shutil.rmtree(persist_directory)


def store_chunks_in_db(chunks, persist_directory=CHROMA_DB_DIR):
    vector_db = Chroma.from_documents(
        documents=chunks,
        embedding=get_embeddings(),
        persist_directory=persist_directory,
    )

    print(f"Successfully stored {len(chunks)} chunks into {persist_directory}")
    return vector_db
