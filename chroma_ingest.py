import chromadb
from embeddings import embed

client = chromadb.PersistentClient(path="D:/genai_project/chroma_db")
collection = client.get_or_create_collection(
    name="atlq_docs",
    metadata={"hnsw:space": "cosine"}
)


# ------------- SCHEMA DOCUMENTS -------------
schema_docs = [
    {
        "id": "schema_t_shirts",
        "text": (
            "TABLE t_shirts: "
            "t_shirt_id INT PRIMARY KEY, "
            "brand ENUM('Van Huesen','Levi','Nike','Adidas'), "
            "color ENUM('Red','Blue','Black','White'), "
            "size ENUM('XS','S','M','L','XL'), "
            "price INT, "
            "stock_quantity INT"
        ),
        "metadata": {"type": "schema", "table": "t_shirts"}
    },
    {
        "id": "schema_discounts",
        "text": (
            'TABLE discounts: '
            'discount_id INT PRIMARY KEY, '
            't_shirt_id INT (FK → t_shirts.t_shirt_id), '
            'pct_discount DECIMAL(5,2)'
        ),
        "metadata": {"type": "schema", "table": "discounts"}
    }
]


# ------------- METRIC DEFINITIONS -------------
metric_docs = [
    {
        "id": "metric_discount_amount",
        "text": "discount_amount = price * (pct_discount / 100)",
        "metadata": {"type": "metric", "metric": "discount_amount"}
    },
    {
        "id": "metric_discounted_price",
        "text": "discounted_price = price - (price * (pct_discount / 100))",
        "metadata": {"type": "metric", "metric": "discounted_price"}
    },
    {
        "id": "metric_discounted_revenue",
        "text": (
            "discounted_revenue = (price - (price * pct_discount / 100)) * stock_quantity"
        ),
        "metadata": {"type": "metric", "metric": "discounted_revenue"}
    }
]


# ------------- FEW-SHOT EXAMPLES -------------
example_docs = [
    {
        "id": "ex_stock_color_size",
        "text": (
            "Q: How many Nike t-shirts do we have in XS and White?\n"
            "SQL: SELECT SUM(stock_quantity) AS total_stock "
            "FROM t_shirts WHERE brand='Nike' AND size='XS' AND color='White';"
        ),
        "metadata": {"type": "example", "tags": "filter,stock"}
    },
    {
        "id": "ex_brand_highest_stock",
        "text": (
            "Q: Which brand has the highest stock?\n"
            "SQL: SELECT brand, SUM(stock_quantity) AS total_stock "
            "FROM t_shirts GROUP BY brand ORDER BY total_stock DESC LIMIT 1;"
        ),
        "metadata": {"type": "example", "tags": "aggregation,ranking"}
    },
    {
        "id": "ex_discounted_revenue_brand",
        "text": (
            "Q: What is the total discounted revenue for Levi?\n"
            "SQL: SELECT SUM((price - (price * pct_discount / 100)) * stock_quantity) "
            "AS discounted_revenue "
            "FROM t_shirts ts JOIN discounts d ON ts.t_shirt_id = d.t_shirt_id "
            "WHERE brand='Levi';"
        ),
        "metadata": {"type": "example", "tags": "revenue,discount"}
    },
    {
        "id": "ex_compare_two_brands",
        "text": (
            "Q: Compare Nike and Adidas performance.\n"
            "SQL: SELECT brand, SUM(stock_quantity) AS total_stock, "
            "AVG(price) AS avg_price "
            "FROM t_shirts WHERE brand IN ('Nike','Adidas') "
            "GROUP BY brand;"
        ),
        "metadata": {"type": "example", "tags": "comparison"}
    }
]


# Combine all docs
all_docs = schema_docs + metric_docs + example_docs

texts = [d["text"] for d in all_docs]
embeddings = embed(texts)
ids = [d["id"] for d in all_docs]
metadatas = [d["metadata"] for d in all_docs]

collection.add(
    ids=ids,
    documents=texts,
    metadatas=metadatas,
    embeddings=embeddings
)

print("✅ Ingestion complete. Documents added:", len(all_docs))
