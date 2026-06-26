from langchain_community.document_loaders import DirectoryLoader, PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

from helper import CHUNK_OVERLAP, CHUNK_SIZE, enrich_document_metadata


def get_chunks(docs_path):
    loader = DirectoryLoader(
        docs_path,
        glob="*.pdf",
        loader_cls=PyPDFLoader,
        recursive=True,
    )
    documents = loader.load()

    for doc in documents:
        doc.page_content = doc.page_content.encode("utf-8", "ignore").decode("utf-8")
        enrich_document_metadata(doc)

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
    )

    return text_splitter.split_documents(documents)
