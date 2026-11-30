import pandas as pd
import numpy as np

def profile(df: pd.DataFrame):
    numeric = df.select_dtypes(include="number")
    return {
        "rows": int(len(df)), "columns": int(len(df.columns)),
        "column_names": [str(c) for c in df.columns],
        "dtypes": {str(k): str(v) for k, v in df.dtypes.items()},
        "missing": {str(k): int(v) for k, v in df.isna().sum().items()},
        "duplicate_rows": int(df.duplicated().sum()),
        "numeric_summary": numeric.describe().replace({np.nan: None}).to_dict(),
        "memory_bytes": int(df.memory_usage(deep=True).sum())
    }

def preview(df, limit=100):
    view = df.head(limit).astype(object).where(pd.notna(df.head(limit)), None)
    return view.to_dict(orient="records")

def answer_question(df, question):
    q = question.lower().strip()
    numeric = list(df.select_dtypes(include="number").columns)
    if any(x in q for x in ("missing", "null", "empty")):
        result = {str(c): int(v) for c, v in df.isna().sum().items()}
        return {"kind":"missing_values","answer":"Missing-value counts by column.","result":result}
    if "duplicate" in q:
        n = int(df.duplicated().sum())
        return {"kind":"duplicates","answer":f"The dataset contains {n} duplicate rows.","result":{"duplicate_rows":n}}
    if any(x in q for x in ("summary","describe","statistics")):
        result = df[numeric].describe().replace({np.nan: None}).to_dict() if numeric else {}
        return {"kind":"descriptive_statistics","answer":"Descriptive statistics for numeric columns.","result":result}
    if numeric and any(x in q for x in ("highest","maximum","max")):
        col = next((c for c in numeric if str(c).lower() in q), numeric[0])
        idx = df[col].idxmax()
        return {"kind":"maximum","answer":f"Maximum {col}: {df.loc[idx,col]}.","result":{"column":str(col),"value":float(df.loc[idx,col]),"row_index":int(idx)}}
    if numeric and any(x in q for x in ("lowest","minimum","min")):
        col = next((c for c in numeric if str(c).lower() in q), numeric[0])
        idx = df[col].idxmin()
        return {"kind":"minimum","answer":f"Minimum {col}: {df.loc[idx,col]}.","result":{"column":str(col),"value":float(df.loc[idx,col]),"row_index":int(idx)}}
    if numeric and any(x in q for x in ("average","mean")):
        col = next((c for c in numeric if str(c).lower() in q), numeric[0])
        value = float(df[col].mean()) if df[col].notna().any() else None
        return {"kind":"mean","answer":f"Mean of {col}: {value}.","result":{"column":str(col),"mean":value}}
    if len(numeric) >= 2 and "correlation" in q:
        return {"kind":"correlation","answer":"Pearson correlation matrix for numeric columns.","result":df[numeric].corr().round(4).replace({np.nan: None}).to_dict()}
    return {"kind":"unsupported","answer":"This request is not supported by the current deterministic analysis engine. Try missing values, duplicates, descriptive statistics, maximum, minimum, mean or correlations.","result":None}
