"""Allowlisted deterministic analytics tools for the AI orchestration layer."""
from dataclasses import dataclass
from typing import Callable
import pandas as pd
from .analytics import profile, answer_question

@dataclass(frozen=True)
class Tool:
    name: str
    description: str
    run: Callable

def _column(df: pd.DataFrame, requested: str | None):
    if requested and requested in df.columns:
        return requested
    raise ValueError("Select a valid column from the dataset.")

def missing_report(df, args):
    return {"missing": {str(c): int(n) for c, n in df.isna().sum().items()}}

def duplicate_report(df, args):
    return {"duplicate_rows": int(df.duplicated().sum())}

def describe_numeric(df, args):
    numeric = df.select_dtypes(include="number")
    return numeric.describe().to_dict()

def aggregate(df, args):
    group = _column(df, args.get("group_by"))
    value = _column(df, args.get("value"))
    operation = args.get("operation", "sum")
    if operation not in {"sum", "mean", "median", "min", "max", "count"}:
        raise ValueError("Unsupported aggregation.")
    series = df.groupby(group, dropna=False)[value]
    result = getattr(series, operation)()
    return [{"group": str(k), "value": None if pd.isna(v) else float(v)} for k, v in result.items()]

def correlation(df, args):
    numeric = df.select_dtypes(include="number")
    if len(numeric.columns) < 2:
        raise ValueError("At least two numeric columns are required.")
    return numeric.corr().round(6).where(pd.notna(numeric.corr()), None).to_dict()

TOOLS = {
    "profile_dataset": Tool("profile_dataset", "Rows, columns, types, missingness and duplicates", lambda df, a: profile(df)),
    "missing_report": Tool("missing_report", "Missing-value counts by column", missing_report),
    "duplicate_report": Tool("duplicate_report", "Duplicate row count", duplicate_report),
    "describe_numeric": Tool("describe_numeric", "Descriptive statistics for numeric columns", describe_numeric),
    "group_aggregate": Tool("group_aggregate", "Group a column and aggregate a numeric or categorical field", aggregate),
    "correlation_matrix": Tool("correlation_matrix", "Pearson correlation matrix", correlation),
}

def execute_tool(name: str, df: pd.DataFrame, arguments: dict | None = None):
    """Execute only a registered tool; never evaluate model-generated code."""
    if name not in TOOLS:
        raise ValueError("Tool is not allowlisted.")
    return TOOLS[name].run(df, arguments or {})

def route_question(df: pd.DataFrame, question: str):
    """Small deterministic intent router; an LLM may later propose tool+args."""
    q = question.lower()
    if any(k in q for k in ("missing", "null", "empty")):
        name = "missing_report"
    elif "duplicate" in q:
        name = "duplicate_report"
    elif "correlation" in q:
        name = "correlation_matrix"
    elif any(k in q for k in ("describe", "statistics", "summary")):
        name = "describe_numeric"
    else:
        return answer_question(df, question)
    return {"kind": name, "answer": TOOLS[name].description, "result": execute_tool(name, df)}
