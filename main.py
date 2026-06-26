import argparse
import subprocess
import sys

from helper import CHROMA_DB_DIR, has_openai_api_key
from pipeline import index_exists, ingest
from query_engine import run_query


def query_loop():
    print("\nAsk questions about your lecture notes. Type 'quit' to exit.\n")

    while True:
        question = input("Ask a question about a specific unit: ").strip()
        if not question:
            continue
        if question.lower() in {"quit", "exit", "q"}:
            print("Goodbye.")
            break

        response = run_query(question)
        print("\n--- ANSWER ---")
        print(response["answer"])
        if response.get("persona_label"):
            print(f"\nMode: {response['persona_label']}")
        if response["sources"]:
            print("\nSources:", ", ".join(response["sources"]))
        for citation in response.get("citations", []):
            print(f"  - {citation['filename']} (p. {citation['page']}): {citation['excerpt'][:100]}...")
        print()


def launch_ui():
    subprocess.run(
        [sys.executable, "-m", "streamlit", "run", "app.py"],
        check=False,
    )


def main():
    parser = argparse.ArgumentParser(description="Academic RAG notebook")
    parser.add_argument(
        "--reindex",
        action="store_true",
        help="Force re-ingestion even if an index already exists",
    )
    parser.add_argument(
        "--ui",
        action="store_true",
        help="Launch the Streamlit web interface",
    )
    args = parser.parse_args()

    if args.ui:
        launch_ui()
        return

    if not has_openai_api_key():
        print("Error: OPENAI_API_KEY not found. Add it to your .env file.")
        sys.exit(1)

    if args.reindex or not index_exists():
        print("Ingesting and splitting documents...")
        print("Generating embeddings and storing in ChromaDB...")
        ingest(reindex=args.reindex)
        print("Index ready.")
    else:
        print(f"Using existing index at {CHROMA_DB_DIR}. Pass --reindex to rebuild.")

    query_loop()


if __name__ == "__main__":
    main()
