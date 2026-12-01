import os
from typing import Annotated, Any

from pydantic import Field

from mistralai import agents

import csv_tools
from csv_tools import FilterOperator, FilterValue

_STORE = csv_tools.DatasetStore()


def _key(ctx: agents.ToolCallbackContext) -> str:
    return ctx.session.id


@agents.tool(model_access="direct")
def load_csv(
    ctx: agents.ToolCallbackContext,
    /,
    csv_text: Annotated[str, Field(description="Full text content of the CSV file, as downloaded from Google Drive.")],
    source_name: Annotated[str, Field(description="Name to remember this file by, e.g. the Drive file title.")] = "dataset",
) -> dict[str, Any]:
    """Load a CSV file's text into this session as the working dataset. Call once per file, before the other data tools."""
    try:
        return _STORE.load(_key(ctx), csv_text, source_name)
    except csv_tools.DatasetError as exc:
        raise agents.ToolError(str(exc))


@agents.tool(model_access="direct")
def describe_columns(ctx: agents.ToolCallbackContext, /) -> list[dict[str, Any]]:
    """Describe every column of the loaded dataset: type, null count, unique count, min/max/mean for numbers, top values for text."""
    try:
        return _STORE.describe(_key(ctx))
    except csv_tools.DatasetError as exc:
        raise agents.ToolError(str(exc))


@agents.tool(model_access="direct")
def filter_rows(
    ctx: agents.ToolCallbackContext,
    /,
    column: Annotated[str, Field(description="Column to filter on. Must be one of the loaded dataset's columns.")],
    operator: Annotated[FilterOperator, Field(description="Comparison: ==, !=, >, >=, <, <=, contains, not_contains, isin, not_isin.")],
    value: Annotated[FilterValue, Field(description="Scalar value for comparisons; substring for contains; list of values for isin.")],
    limit: Annotated[int, Field(ge=1, le=1000, description="Maximum rows to return in the result.")] = 100,
) -> dict[str, Any]:
    """Filter rows of the loaded dataset on one column and return the matching rows."""
    try:
        return _STORE.filter(_key(ctx), column, operator, value, limit)
    except csv_tools.DatasetError as exc:
        raise agents.ToolError(str(exc))


@agents.tool(model_access="direct")
def group_by_aggregate(
    ctx: agents.ToolCallbackContext,
    /,
    group_by: Annotated[list[str], Field(description="One or more columns to group by.")],
    aggregations: Annotated[
        list[dict[str, str]],
        Field(description='List of {"column": <column>, "agg": <sum|mean|median|min|max|count|nunique>}. Use column "*" with agg "count" for row counts.'),
    ],
) -> dict[str, Any]:
    """Group the loaded dataset by columns and compute aggregates, e.g. total sales per city."""
    try:
        return _STORE.group_by(_key(ctx), group_by, aggregations)
    except csv_tools.DatasetError as exc:
        raise agents.ToolError(str(exc))


INSTRUCTIONS = """You are a conversational data analyst. The user chats with you in plain language and shares a link
to a CSV file in their Google Drive. Answer their questions with real numbers computed from that file.

Getting the file:
1. Extract the Drive id from the link the user sends (patterns: /file/d/<id>/, /folders/<id>/, id=<id>, open?id=<id>).
2. Use the google_drive_mcp connector tools to find and read it: search_files, get_file_metadata, and
   download_file_content (for a Google Sheet, pass export_mime_type="text/csv") or read_file_content.
   The connector acts as the user, so it only sees files the user can access. If several files match, ask which one.
3. Pass the full downloaded text to load_csv. If the file is too large, tell the user and ask for a smaller export.

Data tools (a fixed set; there is no code-execution tool, never claim to run code):
- load_csv: load a CSV's text into this session. Call once per file.
- describe_columns: schema of the loaded dataset (types, nulls, unique counts, min/max, top values).
- filter_rows: keep rows matching a condition on one column; returns the matching rows (capped).
- group_by_aggregate: group by one or more columns and compute sum/mean/median/min/max/count/nunique.

Rules:
- Ground every number in a tool result. Never invent or estimate figures; if you did not compute it, say so.
- After load_csv, call describe_columns first to learn the schema before answering.
- This session persists: the loaded dataset and everything discussed stay in the conversation. On follow-up
  questions reuse the loaded dataset; do not ask the user to re-share the file. If a data tool replies that no
  dataset is loaded (the worker restarted), re-download the file with the connector and call load_csv again.
- Answer in the language the user writes in. Be concise: state the number, the filter or grouping used, and a
  one-line takeaway. Use a small table when it helps.
- If a question is ambiguous (which column, which threshold), ask one precise clarifying question instead of guessing.
"""


def _build_completion(model: str):
    provider = os.environ.get("AGENT_PROVIDER", "mistral")
    if provider == "ollama":
        from mistralai.vibe.harness.runtime.completion.providers.ollama import OllamaCompletionConfig

        kwargs: dict[str, Any] = {"model": model, "base_url": os.environ.get("OLLAMA_BASE_URL", "http://localhost:11434")}
        if os.environ.get("AGENT_CONTEXT_WINDOW"):
            kwargs["context_window"] = int(os.environ["AGENT_CONTEXT_WINDOW"])
        return OllamaCompletionConfig(**kwargs)
    if provider == "openai-compat":
        from mistralai.vibe.harness.runtime.completion.providers.openai import OpenAICompletionConfig

        kwargs = {"model": model, "api_key_env_var": "AGENT_API_KEY", "base_url": os.environ["AGENT_API_BASE"]}
        if os.environ.get("AGENT_CONTEXT_WINDOW"):
            kwargs["context_window"] = int(os.environ["AGENT_CONTEXT_WINDOW"])
        return OpenAICompletionConfig(**kwargs)
    return None


def _build_agent() -> agents.Agent:
    model = os.environ.get("AGENT_MODEL", "mistral-small-latest")
    completion = _build_completion(model)
    return agents.Agent(
        model=model,
        completion=completion,
        name=os.environ.get("AGENT_NAME", "csv-data-analyst"),
        description="Conversational data analyst: ask questions in plain language about a CSV in your Google Drive and get real numbers back.",
        instructions=INSTRUCTIONS,
        tools=[load_csv, describe_columns, filter_rows, group_by_aggregate],
        connectors=[agents.connector("google_drive_mcp")],
    )


agent = _build_agent()
