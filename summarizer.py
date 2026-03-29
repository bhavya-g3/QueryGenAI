import json
from llm_client import LLMClient

# LM Studio model
client = LLMClient(
    base_url="http://127.0.0.1:1234/v1",
    model="meta-llama-3.1-8b-instruct",
)


SUMMARY_SYSTEM_PROMPT = """
You are a Business Intelligence (BI) summarizer.

Your job:
- Read SQL results (a list of rows)
- Provide an accurate, short summary
- Suggest a visualization type: "table", "bar", "line", "pie", or "none"

STRICT RULES:
- Base your summary ONLY on the SQL result and the SQL query.
- Do not add information that is not present.
- Output MUST be valid JSON with keys:
  "summary", "chart"
- No markdown, no extra commentary.
"""


def build_summary_prompt(user_query, sql, result_rows):
    """
    Create a safe JSON summary request prompt.
    """
    result_json = json.dumps(result_rows, indent=2)

    return f"""
{SUMMARY_SYSTEM_PROMPT}

### USER QUESTION
{user_query}

### SQL USED
{sql}

### SQL RESULT (JSON)
{result_json}

### OUTPUT FORMAT
Return ONLY a JSON object:
{{
  "summary": "<short natural language insight>",
  "chart": "<table|bar|line|pie|none>"
}}
"""


def summarize_answer(user_query, sql, result):
    prompt = build_summary_prompt(user_query, sql, result)
    raw = client.call_llm(prompt)

    try:
        parsed = json.loads(raw)
        return parsed
    except:
        return {
            "summary": f"Could not parse summarizer output. Raw LLM output:\n{raw}",
            "chart": "table"
        }
