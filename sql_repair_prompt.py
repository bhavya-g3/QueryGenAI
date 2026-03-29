def build_repair_prompt(bad_sql: str, error_msg: str, schema_docs: list):
    schema_text = "\n".join(schema_docs)
    return f"""
You generated invalid SQL.

### BAD SQL
{bad_sql}

### ERROR
{error_msg}

### SCHEMA
{schema_text}

Fix the SQL. Return JSON only:

{{
  "sql": "<fixed query>",
  "explain": "<one sentence>"
}}
"""
