from sql_validator import validate_sql
from mysql_runner import run_query
from prompt_builder import build_prompt
from llm_client import LLMClient
import json

# Instantiate LLM client (LM Studio)
client = LLMClient(
    base_url="http://127.0.0.1:1234/v1",
    model="meta-llama-3.1-8b-instruct",
)


def build_repair_prompt(bad_sql, error_msg, schema_docs):
    schema_block = "\n".join(schema_docs)
    return f"""
You produced invalid SQL.

### BAD SQL
{bad_sql}

### MYSQL ERROR
{error_msg}

### SCHEMA
{schema_block}

Fix the SQL. Return ONLY JSON:
{{
  "sql": "<fixed sql>",
  "explain": "<one sentence>"
}}
"""


def sql_execute_with_repair(user_query, rag_context):
    """
    Full SQL execution pipeline:
    1. Build RAG prompt
    2. Generate SQL with LLM
    3. Validate SQL
    4. Execute SQL
    5. Auto-repair if MySQL fails
    Always returns: (success: bool, result OR error, executed_sql OR None)
    """

    # ----------------------------------------------------------
    # STEP 1 — Build initial prompt for LLM
    # ----------------------------------------------------------
    prompt = build_prompt(
        schema_docs=rag_context["schema_docs"],
        metric_docs=rag_context["metric_docs"],
        few_shots=rag_context["few_shot_examples"],
        user_query=user_query,
        history=[]
    )

    # ----------------------------------------------------------
    # STEP 2 — Ask LLM for SQL
    # ----------------------------------------------------------
    raw_response = client.call_llm(prompt)

    try:
        parsed = json.loads(raw_response)
        sql = parsed["sql"]
    except:
        return False, f"LLM did not return valid JSON.\n{raw_response}", None

    # ----------------------------------------------------------
    # STEP 3 — Validate the SQL
    # ----------------------------------------------------------
    ok, msg = validate_sql(sql)
    if not ok:
        return False, f"SQL validation failed: {msg}", sql

    # ----------------------------------------------------------
    # STEP 4 — Execute SQL in MySQL
    # ----------------------------------------------------------
    success, result = run_query(sql)

    # If the SQL succeeded immediately
    if success:
        return True, result, sql

    # ----------------------------------------------------------
    # STEP 5 — SQL FAILED → AUTO-REPAIR
    # ----------------------------------------------------------
    repair_prompt = build_repair_prompt(sql, result, rag_context["schema_docs"])
    repair_raw = client.call_llm(repair_prompt)

    try:
        repaired = json.loads(repair_raw)
        fixed_sql = repaired["sql"]
    except:
        return False, f"Auto-repair failed. Raw LLM output:\n{repair_raw}", sql

    # Validate the repaired SQL
    ok, msg = validate_sql(fixed_sql)
    if not ok:
        return False, f"Repaired SQL invalid: {msg}", fixed_sql

    # Attempt execution again
    final_success, final_result = run_query(fixed_sql)

    if not final_success:
        return False, f"MySQL error even after repair: {final_result}", fixed_sql

    # FINAL SUCCESS
    return True, final_result, fixed_sql
