import json
from sentence_transformers import SentenceTransformer
import faiss
import numpy as np
from typing import List, Dict

# Load and chunk the case file
def chunk_case_file(case_json: Dict) -> List[Dict]:
    chunks = []

    # Case summary
    chunks.append({
        "type": "case_summary",
        "text": case_json.get("case_summary", "")
    })

    # Charges (support multiple schemas: section/statute and charge/description)
    for charge in case_json.get("charges", []):
        section = charge.get("section") or charge.get("statute") or ""
        title = charge.get("charge") or charge.get("description") or ""
        text = f"{section}: {title}".strip().strip(":")
        chunks.append({
            "type": "charge",
            "text": text or (section or title)
        })

    # Evidence (support list or dict of lists)
    evidence = case_json.get("evidence", [])
    if isinstance(evidence, list):
        for item in evidence:
            chunks.append({
                "type": "evidence",
                "text": item
            })
    elif isinstance(evidence, dict):
        for key, arr in evidence.items():
            if isinstance(arr, list):
                for item in arr:
                    chunks.append({
                        "type": "evidence",
                        "text": item
                    })

    # Witnesses and cross-exam (support keys: prosecution/defense or *_witnesses)
    witnesses_group = case_json.get("witnesses", {})
    pros_witnesses = witnesses_group.get("prosecution") or witnesses_group.get("prosecution_witnesses") or []
    def_witnesses = witnesses_group.get("defense") or witnesses_group.get("defense_witnesses") or []

    for role, witness_list in [("prosecution", pros_witnesses), ("defense", def_witnesses)]:
        for witness in witness_list:
            name = witness.get("name", "Witness")
            testimony = witness.get("testimony") or witness.get("statement") or ""
            chunks.append({
                "type": f"witness_{role}",
                "name": name,
                "text": testimony
            })
            for qa in witness.get("cross_examination", []):
                q = qa.get("question", "")
                a = qa.get("answer", "")
                chunks.append({
                    "type": f"cross_exam_{role}",
                    "name": name,
                    "text": f"Q: {q} A: {a}".strip()
                })

    # Legal arguments
    for role in ["prosecution", "defense"]:
        for arg in case_json.get("legal_arguments", {}).get(role, []):
            chunks.append({
                "type": f"legal_argument_{role}",
                "text": arg
            })

    return chunks

# Initialize embedding model
model = SentenceTransformer('all-MiniLM-L6-v2')

def embed_chunks(chunks: List[Dict]) -> np.ndarray:
    texts = [chunk["text"] for chunk in chunks]
    embeddings = model.encode(texts, convert_to_numpy=True, show_progress_bar=True)
    return embeddings

def build_faiss_index(embeddings: np.ndarray) -> faiss.IndexFlatIP:
    dimension = embeddings.shape[1]
    index = faiss.IndexFlatIP(dimension)  # Inner product for similarity
    faiss.normalize_L2(embeddings)       # Normalize for cosine similarity
    index.add(embeddings)
    return index

def search_index(query: str, index: faiss.IndexFlatIP, chunks: List[Dict], top_k: int = 5) -> List[Dict]:
    query_vec = model.encode([query], convert_to_numpy=True)
    faiss.normalize_L2(query_vec)
    distances, indices = index.search(query_vec, top_k)
    results = []
    for idx in indices[0]:
        results.append(chunks[idx])
    return results

if __name__ == "__main__":
    # Load case file
    with open("case_file.json", "r") as f:
        case_json = json.load(f)

    # Chunk the case file
    chunks = chunk_case_file(case_json)

    # Generate embeddings
    embeddings = embed_chunks(chunks)

    # Build FAISS index
    index = build_faiss_index(embeddings)

    # Example query
    query = "Tell me about the fingerprint evidence"
    results = search_index(query, index, chunks)

    print("Top relevant chunks:")
    for res in results:
        print(f"Type: {res['type']}, Text: {res['text']}\n")
