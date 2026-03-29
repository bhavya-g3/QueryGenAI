from typing import List, Dict

SYSTEM_PROMPT = """
You are a highly accurate SQL expert designed for the MySQL database `atliq_tshirts`.

# STRICT RULES
- Use ONLY table/column names from the given schema context.
- Use ONLY metrics provided.
- Do NOT invent tables, columns, or functions.
- The output MUST be JSON ONLY:

{
  "sql": "<SQL QUERY>",
  "explain": "<one short sentence>"
}

Do NOT include markdown, explanations, or text outside the JSON.
"""


def format_schema(schema_docs: List[str]) -> str:
    block = "\n".join(schema_docs)
    return f"### DATABASE SCHEMA\n{block}\n"


def format_metrics(metric_docs: List[str]) -> str:
    block = "\n".join(metric_docs)
    return f"### METRIC DEFINITIONS\n{block}\n"


def format_examples(example_docs: List[str]) -> str:
    block = "\n\n".join(example_docs)
    return f"### FEW-SHOT EXAMPLES\n{block}\n"


def format_conversation(history: List[Dict]):
    """
    history: [{"user": "...", "assistant": "..."}]
    """
    if not history:
        return ""

    formatted = "### CONVERSATION HISTORY\n"
    for turn in history:
        if "user" in turn:
            formatted += f"User: {turn['user']}\n"
        if "assistant" in turn:
            formatted += f"Assistant: {turn['assistant']}\n"
    return formatted + "\n"


def build_prompt(schema_docs, metric_docs, few_shots, user_query, history=None):
    """
    Builds the final prompt to feed into LM Studio.

    This prompt contains:
    - SYSTEM PROMPT
    - SCHEMA
    - METRICS
    - FEW-SHOT EXAMPLES
    - CONVERSATION HISTORY
    - USER QUERY + JSON formatting instructions
    """
    if history is None:
        history = []

    prompt = SYSTEM_PROMPT
    prompt += "\n\n"
    prompt += format_schema(schema_docs)
    prompt += format_metrics(metric_docs)
    prompt += format_examples(few_shots)
    prompt += format_conversation(history)

    # Final user query section
    prompt += "### USER QUESTION\n"
    prompt += user_query + "\n\n"
    prompt += "### OUTPUT FORMAT\nReturn ONLY a JSON object with keys: sql, explain.\n"

    return prompt
