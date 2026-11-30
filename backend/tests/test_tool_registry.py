import pandas as pd
import pytest
from app.tool_registry import execute_tool, route_question

def test_tool_registry_rejects_unknown_tools():
    with pytest.raises(ValueError):
        execute_tool("run_python", pd.DataFrame({"x": [1]}))

def test_missing_question_routes_to_missing_report():
    result = route_question(pd.DataFrame({"x": [1, None]}), "show missing values")
    assert result["kind"] == "missing_report"
    assert result["result"]["missing"]["x"] == 1

def test_duplicate_question_routes_to_duplicate_tool():
    result = route_question(pd.DataFrame({"x": [1, 1]}), "count duplicates")
    assert result["result"]["duplicate_rows"] == 1
