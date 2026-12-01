import os
from typing import Any

from fastmcp import FastMCP

import csv_tools

mcp = FastMCP("csv-data-tools")

_store = csv_tools.DatasetStore()
_KEY = os.environ.get("CSV_MCP_KEY", "default")


@mcp.tool
def load_csv(csv_text: str, source_name: str = "dataset") -> dict[str, Any]:
    """Load a CSV file's full text as the working dataset. Call once per file, before the other tools.

    csv_text: full text content of the CSV, e.g. downloaded from Google Drive.
    source_name: name to remember this file by.
    """
    try:
        return _store.load(_KEY, csv_text, source_name)
    except csv_tools.DatasetError as exc:
        raise ValueError(str(exc))


@mcp.tool
def describe_columns() -> list[dict[str, Any]]:
    """Describe every column of the loaded dataset: type, null count, unique count, min/max/mean for numbers, top values for text."""
    try:
        return _store.describe(_KEY)
    except csv_tools.DatasetError as exc:
        raise ValueError(str(exc))


@mcp.tool
def filter_rows(column: str, operator: str, value: Any, limit: int = 100) -> dict[str, Any]:
    """Filter rows of the loaded dataset on one column and return the matching rows.

    operator: one of ==, !=, >, >=, <, <=, contains, not_contains, isin, not_isin.
    value: scalar for comparisons, substring for contains, list of values for isin.
    limit: maximum rows to return (capped).
    """
    try:
        return _store.filter(_KEY, column, operator, value, limit)
    except csv_tools.DatasetError as exc:
        raise ValueError(str(exc))


@mcp.tool
def group_by_aggregate(group_by: list[str], aggregations: list[dict[str, str]]) -> dict[str, Any]:
    """Group the loaded dataset by columns and compute aggregates.

    group_by: one or more column names.
    aggregations: list of {"column": <column>, "agg": <sum|mean|median|min|max|count|nunique>};
    use column "*" with agg "count" for row counts per group.
    """
    try:
        return _store.group_by(_KEY, group_by, aggregations)
    except csv_tools.DatasetError as exc:
        raise ValueError(str(exc))


if __name__ == "__main__":
    mcp.run()
