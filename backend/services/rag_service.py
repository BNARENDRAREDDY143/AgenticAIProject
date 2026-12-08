"""Chroma vector indexing and source-aware retrieval using Nomic embeddings."""
from config import CHROMA_DIR, OLLAMA_BASE_URL

_client = None
_collection = None

def collection():
    global _client, _collection
    if _collection is None:
        import chromadb
        _client = chromadb.PersistentClient(path=str(CHROMA_DIR))
        _collection = _client.get_or_create_collection("research_papers")
    return _collection

def embedder():
    from langchain_ollama import OllamaEmbeddings
    return OllamaEmbeddings(model="nomic-embed-text", base_url=OLLAMA_BASE_URL)

def index_paper(paper_id: int, title: str, chunks):
    col = collection()
    old = col.get(where={"paper_id": paper_id})
    if old.get("ids"):
        col.delete(ids=old["ids"])
    if not chunks:
        return
    embeddings = embedder().embed_documents([chunk["text"] for chunk in chunks])
    ids = [f"paper-{paper_id}-chunk-{i}" for i in range(len(chunks))]
    col.add(ids=ids, embeddings=embeddings, documents=[c["text"] for c in chunks],
            metadatas=[{"paper_id": paper_id, "title": title, "page": c["page"]} for c in chunks])

def delete_paper(paper_id: int):
    col = collection()
    matches = col.get(where={"paper_id": paper_id})
    if matches.get("ids"):
        col.delete(ids=matches["ids"])

def retrieve(question: str, paper_ids=None, limit=6):
    col = collection()
    if col.count() == 0:
        return []
    kwargs = {"query_embeddings": [embedder().embed_query(question)], "n_results": min(limit, col.count())}
    if paper_ids:
        kwargs["where"] = {"paper_id": {"$in": paper_ids}}
    result = col.query(**kwargs)
    docs = []
    for content, metadata, distance in zip(result["documents"][0], result["metadatas"][0], result["distances"][0]):
        docs.append({"content": content, "paper_id": metadata["paper_id"], "title": metadata["title"], "page": metadata["page"], "distance": distance})
    return docs

def paper_documents(paper_ids):
    from langchain_core.documents import Document
    col = collection()
    docs = []
    for paper_id in paper_ids:
        result = col.get(where={"paper_id": paper_id}, include=["documents", "metadatas"])
        docs.extend(Document(page_content=text, metadata=metadata) for text, metadata in zip(result["documents"], result["metadatas"]))
    return docs
