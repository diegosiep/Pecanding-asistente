import io
import json
import os
from typing import Any, Literal, Union

import pandas as pd

MAX_CSV_CHARS = int(os.environ.get("MAX_CSV_CHARS", "2000000"))
MAX_ROWS = int(os.environ.get("MAX_ROWS", "200000"))
MAX_RETURN_ROWS = int(os.environ.get("MAX_RETURN_ROWS", "100"))
MAX_GROUPS = int(os.environ.get("MAX_GROUPS", "500"))

FilterOperator = Literal["==", "!=", ">", ">=", "<", "<=", "contains", "not_contains", "isin", "not_isin"]
Aggregation = Literal["sum", "mean", "median", "min", "max", "count", "nunique"]
FilterValue = Union[bool, int, float, str, list[Any]]

AGGREGATIONS = ("sum", "mean", "median", "min", "max", "count", "nunique")


class DatasetError(ValueError):
    pass


def _scalar(value: Any) -> Any:
    if value is None:
        return None
    try:
        if pd.isna(value):
            return None
    except (TypeError, ValueError):
        pass
    if hasattr(value, "item"):
        return value.item()
    return value


def _records(df: pd.DataFrame) -> list[dict[str, Any]]:
    return json.loads(df.to_json(orient="records", date_format="iso"))


def _coerce_value(series: pd.Series, value: Any) -> Any:
    if isinstance(value, list):
        return value
    if isinstance(value, str):
        if pd.api.types.is_numeric_dtype(series):
            try:
                return float(value)
            except ValueError:
                return value
        if pd.api.types.is_datetime64_any_dtype(series):
            try:
                return pd.to_datetime(value)
            except (ValueError, TypeError):
                return value
    return value


class DatasetStore:
    def __init__(self) -> None:
        self._data: dict[str, pd.DataFrame] = {}
        self._sources: dict[str, str] = {}

    def _get(self, key: str) -> pd.DataFrame:
        df = self._data.get(key)
        if df is None:
            raise DatasetError(
                "No dataset is loaded for this key. Download the file (e.g. with a Google Drive MCP tool) "
                "and call load_csv with its full text first."
            )
        return df

    def load(self, key: str, csv_text: str, source_name: str = "dataset") -> dict[str, Any]:
        if len(csv_text) > MAX_CSV_CHARS:
            raise DatasetError(
                f"The file is {len(csv_text)} characters, over the {MAX_CSV_CHARS} limit. "
                "Ask the user to share a smaller export or a sample of the file."
            )
        try:
            df = pd.read_csv(io.StringIO(csv_text), sep=None, engine="python")
        except Exception as exc:
            raise DatasetError(f"Could not parse the text as CSV ({exc}). Check the delimiter and encoding.")
        if df.empty:
            raise DatasetError("The CSV parsed to zero rows. Check the file content.")
        if len(df) > MAX_ROWS:
            raise DatasetError(
                f"The CSV has {len(df)} rows, over the {MAX_ROWS} limit. "
                "Ask the user to share a smaller file or a filtered export."
            )
        self._data[key] = df
        self._sources[key] = source_name
        return {
            "source": source_name,
            "rows": int(len(df)),
            "columns": int(len(df.columns)),
            "column_names": [str(c) for c in df.columns],
            "dtypes": {str(c): str(t) for c, t in df.dtypes.items()},
            "preview": _records(df.head(3)),
        }

    def describe(self, key: str) -> list[dict[str, Any]]:
        df = self._get(key)
        out: list[dict[str, Any]] = []
        for col in df.columns:
            s = df[col]
            entry: dict[str, Any] = {
                "column": str(col),
                "dtype": str(s.dtype),
                "non_null": int(s.notna().sum()),
                "null": int(s.isna().sum()),
                "unique": int(s.nunique(dropna=True)),
            }
            if pd.api.types.is_numeric_dtype(s):
                entry["min"] = _scalar(s.min())
                entry["max"] = _scalar(s.max())
                entry["mean"] = _scalar(s.mean())
            elif pd.api.types.is_datetime64_any_dtype(s):
                entry["min"] = _scalar(s.min())
                entry["max"] = _scalar(s.max())
            else:
                top = s.value_counts(dropna=True).head(5)
                entry["top_values"] = {str(k): int(v) for k, v in top.items()}
            out.append(entry)
        return out

    def filter(
        self,
        key: str,
        column: str,
        operator: str,
        value: Any,
        limit: int = 100,
    ) -> dict[str, Any]:
        df = self._get(key)
        if column not in df.columns:
            raise DatasetError(f"Unknown column {column!r}. Available columns: {list(df.columns)}")
        s = df[column]
        try:
            if operator == "contains":
                mask = s.astype(str).str.contains(str(value), case=False, na=False, regex=False)
            elif operator == "not_contains":
                mask = ~s.astype(str).str.contains(str(value), case=False, na=False, regex=False)
            elif operator == "isin":
                values = value if isinstance(value, list) else [value]
                mask = s.isin(values)
            elif operator == "not_isin":
                values = value if isinstance(value, list) else [value]
                mask = ~s.isin(values)
            elif operator in ("==", "!=", ">", ">=", "<", "<="):
                parsed = _coerce_value(s, value)
                if operator == "==":
                    mask = s == parsed
                elif operator == "!=":
                    mask = s != parsed
                elif operator == ">":
                    mask = s > parsed
                elif operator == ">=":
                    mask = s >= parsed
                elif operator == "<":
                    mask = s < parsed
                else:
                    mask = s <= parsed
            else:
                raise DatasetError(f"Unknown operator {operator!r}. Use ==, !=, >, >=, <, <=, contains, not_contains, isin, not_isin.")
        except TypeError as exc:
            raise DatasetError(f"Cannot compare column {column!r} ({s.dtype}) with {value!r}: {exc}")
        matched = df[mask]
        total = int(len(matched))
        capped = min(limit, MAX_RETURN_ROWS)
        shown = matched.head(capped)
        return {
            "column": column,
            "operator": operator,
            "value": value,
            "matched_rows": total,
            "returned_rows": int(len(shown)),
            "truncated": total > len(shown),
            "rows": _records(shown),
        }

    def group_by(self, key: str, group_by: list[str], aggregations: list[dict[str, str]]) -> dict[str, Any]:
        df = self._get(key)
        if not group_by:
            raise DatasetError("group_by must name at least one column.")
        for col in group_by:
            if col not in df.columns:
                raise DatasetError(f"Unknown group column {col!r}. Available columns: {list(df.columns)}")
        grouped = df.groupby(group_by, dropna=False)
        series_list: list[pd.Series] = []
        names: list[str] = []
        for spec in aggregations:
            col = spec.get("column")
            func = spec.get("agg")
            if func not in AGGREGATIONS:
                raise DatasetError(f"Unknown aggregation {func!r}. Use sum, mean, median, min, max, count or nunique.")
            if func == "count" and col == "*":
                s = grouped.size()
            else:
                if col not in df.columns:
                    raise DatasetError(f"Unknown aggregation column {col!r}. Available columns: {list(df.columns)}")
                if func == "count":
                    s = grouped[col].count()
                elif func == "nunique":
                    s = grouped[col].nunique()
                else:
                    s = grouped[col].agg(func)
            name = f"{col}_{func}"
            while name in names:
                name = name + "_"
            names.append(name)
            series_list.append(s.rename(name))
        result = pd.concat(series_list, axis=1).reset_index()
        total_groups = int(len(result))
        truncated = total_groups > MAX_GROUPS
        if truncated:
            result = result.head(MAX_GROUPS)
        return {
            "group_by": group_by,
            "groups": total_groups,
            "returned_groups": int(len(result)),
            "truncated": truncated,
            "rows": _records(result),
        }
