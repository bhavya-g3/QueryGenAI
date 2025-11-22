import streamlit as st
from sentence_transformers import SentenceTransformer

@st.cache_resource
def load_embedder():
    # 768-dim model (same as your ChromaDB collection)
    return SentenceTransformer("all-mpnet-base-v2")

def embed(texts):
    embedder = load_embedder()

    if isinstance(texts, str):
        texts = [texts]

    return embedder.encode(
        texts,
        show_progress_bar=False,
        convert_to_numpy=True
    )
