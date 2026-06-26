import os

from langchain_classic.chains.query_constructor.base import AttributeInfo
from langchain_classic.retrievers.self_query.base import SelfQueryRetriever
from langchain_community.query_constructors.chroma import ChromaTranslator

from helper import RETRIEVAL_K


def doc_filename(doc) -> str:
    return doc.metadata.get("filename") or os.path.basename(doc.metadata.get("source", "Unknown"))


def build_filename_filter(filenames: list[str]) -> dict:
    if not filenames:
        return {}
    if len(filenames) == 1:
        return {"filename": filenames[0]}
    return {"$or": [{"filename": name} for name in filenames]}


def filter_documents(documents, enabled_filenames: list[str] | None):
    if not enabled_filenames:
        return documents

    enabled = set(enabled_filenames)
    return [doc for doc in documents if doc_filename(doc) in enabled]


def get_self_query_retriever(db, llm):
    metadata_field_info = [
        AttributeInfo(
            name="unit_code",
            description=(
                "The university course code, e.g. 'ACMP 381', 'COMP 371', or 'COMP 381'. "
                "Use this when the user mentions a unit or course code."
            ),
            type="string",
        ),
        AttributeInfo(
            name="filename",
            description=(
                "The exact PDF filename, e.g. 'ACMP 381 E- COMMERCE E-Content.pdf' "
                "or 'COMP 371 Topic One Notes.pdf'."
            ),
            type="string",
        ),
    ]

    return SelfQueryRetriever.from_llm(
        llm,
        db,
        document_contents="Lecture notes from university course units",
        metadata_field_info=metadata_field_info,
        structured_query_translator=ChromaTranslator(),
        search_kwargs={"k": RETRIEVAL_K},
        use_original_query=True,
        verbose=True,
    )


def retrieve_documents(
    db,
    llm,
    question: str,
    enabled_filenames: list[str] | None = None,
):
    retriever = get_self_query_retriever(db, llm)
    docs = retriever.invoke(question)
    docs = filter_documents(docs, enabled_filenames)

    if not docs:
        metadata_filter = build_filename_filter(enabled_filenames or [])
        docs = db.similarity_search(
            question,
            k=RETRIEVAL_K,
            filter=metadata_filter or None,
        )

    return docs


def retrieve_unit_documents(db, unit_code: str, k: int = 24):
    query = f"course overview topics objectives syllabus assignments {unit_code}"
    docs = db.similarity_search(query, k=k, filter={"unit_code": unit_code})
    if docs:
        return docs

    docs = db.similarity_search(query, k=k)
    return [doc for doc in docs if doc.metadata.get("unit_code") == unit_code]


def extract_source_names(documents) -> list[str]:
    return sorted({doc_filename(doc) for doc in documents})


def extract_citations(documents) -> list[dict]:
    citations = []
    seen = set()

    for doc in documents:
        filename = doc_filename(doc)
        page = doc.metadata.get("page", 0)
        page_number = int(page) + 1 if isinstance(page, int) else page
        excerpt = doc.page_content.strip().replace("\n", " ")
        if len(excerpt) > 220:
            excerpt = excerpt[:220] + "..."

        key = (filename, page_number, excerpt[:80])
        if key in seen:
            continue
        seen.add(key)

        citations.append(
            {
                "filename": filename,
                "page": page_number,
                "excerpt": excerpt,
                "path": doc.metadata.get("source", ""),
            }
        )

    return citations
