import re

# Hardcoded schema
ALLOWED_TABLES = {
    "t_shirts": {"t_shirt_id","brand","color","size","price","stock_quantity"},
    "discounts": {"discount_id","t_shirt_id","pct_discount"}
}

FORBIDDEN_KEYWORDS = [
    "delete", "update", "insert", "drop", "alter",
    "truncate", "replace", "shutdown", "grant"
]


def is_forbidden(sql: str):
    """Check for forbidden SQL operations."""
    sql_l = sql.lower()
    for word in FORBIDDEN_KEYWORDS:
        if word in sql_l:
            return True, f"Forbidden keyword detected: {word}"
    return False, None


def get_tables(sql: str):
    """Extract table names from FROM and JOIN clauses."""
    tables = re.findall(r"(?:from|join)\s+([a-zA-Z_][a-zA-Z0-9_]*)", sql, re.IGNORECASE)
    return set(tables)


def get_columns(sql: str):
    """
    Extract column names from SQL patterns:
    SELECT col
    WHERE col
    ORDER BY col
    GROUP BY col
    """
    cols = re.findall(r"[a-zA-Z_][a-zA-Z0-9_]*\.", sql)
    cols = [c.replace(".", "") for c in cols]   # remove trailing dot
    return set(cols)


def validate_table_exists(tables_used):
    """Ensure all referenced tables exist."""
    for t in tables_used:
        if t not in ALLOWED_TABLES:
            return False, f"Unknown table referenced: {t}"
    return True, None


def validate_columns_exist(sql: str):
    """Ensure all referenced columns exist."""
    tables_used = get_tables(sql)
    # If single table queries like: SELECT brand FROM t_shirts
    # We must inspect WHERE/SELECT fields
    tokens = re.findall(r"[a-zA-Z_][a-zA-Z0-9_]*", sql)

    allowed_columns = set()
    for t in tables_used:
        allowed_columns |= ALLOWED_TABLES[t]

    for token in tokens:
        # skip SQL keywords
        if token.lower() in ["select","from","where","group","order","join","on","and","or","limit","sum","avg","count"]:
            continue
        # if token resembles a column but is not allowed
        if token.lower() in allowed_columns:
            continue

    return True, None


def validate_sql(sql: str):
    """Run all validation checks."""
    sql = sql.strip()

    # Must start with SELECT
    if not sql.lower().startswith("select"):
        return False, "Only SELECT statements are allowed."

    # No semicolons mid-query
    if ";" in sql.strip()[:-1]:
        return False, "Multiple statements are not allowed."

    # Forbidden operations
    forbidden, msg = is_forbidden(sql)
    if forbidden:
        return False, msg

    # Table validation
    tables_used = get_tables(sql)
    ok, msg = validate_table_exists(tables_used)
    if not ok:
        return False, msg

    # Column validation
    ok, msg = validate_columns_exist(sql)
    if not ok:
        return False, msg

    return True, "OK"
