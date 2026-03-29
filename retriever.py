import chromadb
from embeddings import embed
import re

# Persistent Chroma client
client = chromadb.PersistentClient(path="D:/genai_project/chroma_db")
collection = client.get_collection("atlq_docs")


# ------------------------------------------------------------
# SQL FINGERPRINT NORMALIZATION (for few-shot diversity)
# ------------------------------------------------------------
def normalize_sql(sql: str) -> str:
    """
    Normalize SQL so we can compare structure between examples.
    - remove extra spaces
    - lowercase keywords
    - replace literals with placeholders
    """
    sql = sql.lower()
    sql = re.sub(r"'[^']*'", "'value'", sql)
    sql = re.sub(r"\s+", " ", sql).strip()
    return sql


# ------------------------------------------------------------
# SELECT DIVERSE FEW-SHOT EXAMPLES
# ------------------------------------------------------------
def select_diverse_examples(example_docs, top_k=4):
    """
    Given many example documents, choose top_k examples
    that have DIVERSE SQL structures.
    """
    selected = []
    seen_fingerprints = set()

    for doc in example_docs:
        # Extract SQL from text
        # Format: "Q: ... SQL: SELECT ..."
        match = re.search(r"SQL:\s*(.*)", doc, re.IGNORECASE)
        if not match:
            continue

        sql = match.group(1)
        fp = normalize_sql(sql)

        if fp not in seen_fingerprints:
            selected.append(doc)
            seen_fingerprints.add(fp)

        if len(selected) >= top_k:
            break

    return selected


# ------------------------------------------------------------
# MAIN RETRIEVAL FUNCTION
# ------------------------------------------------------------
def retrieve_context(query: str, n_schema=3, n_examples=10, final_examples=4):
    """
    Retrieve relevant Schema + Metrics + Examples
    for a user query.
    """

    query_vec = embed([query])

    # ---- Retrieve schema ----
    schema_hits = collection.query(
        query_embeddings=query_vec,
        n_results=n_schema,
        where={"type": "schema"}
    )

    # ---- Retrieve example queries ----
    example_hits = collection.query(
        query_embeddings=query_vec,
        n_results=n_examples,
        where={"type": "example"}
    )

    # ---- Retrieve metric definitions ----
    metric_hits = collection.query(
        query_embeddings=query_vec,
        n_results=2,
        where={"type": "metric"}
    )

    # Extract example docs (strings)
    example_docs = example_hits["documents"][0]

    # Select diverse few-shots
    few_shots = select_diverse_examples(example_docs, top_k=final_examples)

    return {
        "schema_docs": schema_hits["documents"][0],
        "metric_docs": metric_hits["documents"][0],
        "few_shot_examples": few_shots
    }
