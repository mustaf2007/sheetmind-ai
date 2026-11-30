import pandas as pd
from app.analytics import profile, answer_question

def test_profile_counts_rows_columns_and_duplicates():
    df = pd.DataFrame({"value": [1, 1, None], "group": ["a", "a", "b"]})
    result = profile(df)
    assert result["rows"] == 3
    assert result["columns"] == 2
    assert result["duplicate_rows"] == 1
    assert result["missing"]["value"] == 1

def test_question_returns_mean_from_data():
    df = pd.DataFrame({"amount": [2, 4, 6]})
    result = answer_question(df, "What is the average amount?")
    assert result["result"]["mean"] == 4.0
