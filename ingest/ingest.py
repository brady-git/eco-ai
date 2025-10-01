import argparse
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma

from app.settings import settings
from app.embeddings import get_embeddings
from .loaders import load_texts

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True, help="Folder with .md/.txt")
    ap.add_argument("--persist-dir", default=settings.CHROMA_DIR)
    args = ap.parse_args()

    docs_raw = load_texts(args.input)
    if not docs_raw:
        print("No .md or .txt files found in", args.input)
        return

    texts = [d["text"] for d in docs_raw]
    metadatas = [{"source": d["path"]} for d in docs_raw]

    splitter = RecursiveCharacterTextSplitter(chunk_size=800, chunk_overlap=120)
    split_chunks, split_meta = [], []
    for t, m in zip(texts, metadatas):
        chunks = splitter.split_text(t)
        split_chunks.extend(chunks)
        split_meta.extend([m] * len(chunks))

    print(f"Loaded {len(docs_raw)} docs; produced {len(split_chunks)} chunks")

    embeddings = get_embeddings(settings.OPENAI_API_KEY)
    vs = Chroma.from_texts(
        texts=split_chunks,
        embedding=embeddings,
        metadatas=split_meta,
        persist_directory=args.persist_dir,
    )
    vs.persist()
    print(f"Persisted Chroma DB to {args.persist_dir}")

if __name__ == "__main__":
    main()
