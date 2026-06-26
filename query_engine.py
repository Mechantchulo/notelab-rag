from collections.abc import Iterator

from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate

from helper import get_llm, get_vector_db
from personas import get_persona_label, resolve_persona
from retriever_engine import (
    extract_citations,
    extract_source_names,
    retrieve_documents,
    retrieve_unit_documents,
)

ANSWER_PROMPT = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            """You are an academic study assistant. Answer using ONLY the lecture note context below.

Teaching style:
{persona}

Rules:
- Synthesize a helpful answer from the context in the teaching style above.
- If the context only partially covers the question, answer what you can and briefly note any gaps.
- Do not invent facts that are not supported by the context.
- When asked about a course unit, summarize topics, objectives, and scope found in the notes.

Context:
{context}""",
        ),
        ("human", "{question}"),
    ]
)

STUDY_PACK_PROMPT = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            """You are an academic revision coach. Create a study pack using ONLY the lecture notes below.

Unit: {unit_code}

Format the response in Markdown with these sections:
## Unit Summary
A concise overview of the unit (topics, objectives, scope).

## Key Terms Glossary
Bullet list of important terms and short definitions.

## Core Concepts
5-8 bullet points of the most important ideas to remember.

## Practice Questions
Exactly 5 exam-style questions a lecturer might ask. Number them 1-5.

## Revision Checklist
A short checklist of what to review before an exam.

Rules:
- Use only information supported by the context.
- If the context is thin in one area, say so briefly.
- Keep it practical and revision-focused.

Context:
{context}""",
        ),
        ("human", "Generate the full study pack for {unit_code}."),
    ]
)


def _format_docs(documents) -> str:
    return "\n\n".join(doc.page_content for doc in documents)


def _build_retrieval_query(question: str, chat_history: list[dict] | None = None) -> str:
    if not chat_history:
        return question

    recent = chat_history[-4:]
    lines = [f"{message['role']}: {message['content']}" for message in recent]
    return "\n".join(lines + [f"user: {question}"])


def _prepare_query(
    question: str,
    chat_history: list[dict] | None = None,
    enabled_filenames: list[str] | None = None,
) -> tuple[list, list[str], list[dict]]:
    llm = get_llm()
    db = get_vector_db()
    retrieval_query = _build_retrieval_query(question, chat_history)
    documents = retrieve_documents(db, llm, retrieval_query, enabled_filenames)
    sources = extract_source_names(documents)
    citations = extract_citations(documents)
    return documents, sources, citations


def _build_chain_inputs(
    question: str,
    documents,
    persona_key: str,
    custom_persona: str = "",
) -> dict:
    return {
        "context": _format_docs(documents),
        "question": question,
        "persona": resolve_persona(persona_key, custom_persona),
    }


def run_query(
    question: str,
    chat_history: list[dict] | None = None,
    persona_key: str = "default",
    custom_persona: str = "",
    enabled_filenames: list[str] | None = None,
) -> dict:
    documents, sources, citations = _prepare_query(
        question, chat_history, enabled_filenames
    )
    chain = ANSWER_PROMPT | get_llm() | StrOutputParser()
    answer = chain.invoke(
        _build_chain_inputs(question, documents, persona_key, custom_persona)
    )
    return {
        "answer": answer,
        "sources": sources,
        "citations": citations,
        "persona_label": get_persona_label(persona_key),
    }


def stream_query(
    question: str,
    chat_history: list[dict] | None = None,
    persona_key: str = "default",
    custom_persona: str = "",
    enabled_filenames: list[str] | None = None,
) -> tuple[Iterator[str], list[str], list[dict], str]:
    documents, sources, citations = _prepare_query(
        question, chat_history, enabled_filenames
    )
    chain = ANSWER_PROMPT | get_llm(streaming=True) | StrOutputParser()
    inputs = _build_chain_inputs(question, documents, persona_key, custom_persona)
    persona_label = get_persona_label(persona_key)

    def token_stream() -> Iterator[str]:
        yield from chain.stream(inputs)

    return token_stream(), sources, citations, persona_label


def stream_study_pack(unit_code: str) -> tuple[Iterator[str], list[str]]:
    db = get_vector_db()
    documents = retrieve_unit_documents(db, unit_code)
    if not documents:
        raise ValueError(f"No indexed content found for {unit_code}. Rebuild your notebook.")

    chain = STUDY_PACK_PROMPT | get_llm(streaming=True) | StrOutputParser()
    sources = extract_source_names(documents)

    def token_stream() -> Iterator[str]:
        yield from chain.stream(
            {
                "unit_code": unit_code,
                "context": _format_docs(documents),
            }
        )

    return token_stream(), sources
