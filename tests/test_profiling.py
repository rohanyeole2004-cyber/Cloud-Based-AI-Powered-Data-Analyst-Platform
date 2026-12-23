
import pandas as pd

from app.analytics.profiling import (
    get_dataset_overview,
    get_column_profile,
    get_numerical_summary,
)


def test_dataset_overview():
    df = pd.DataFrame({
        "Sales": [100, 200, None],
        "Region": ["East", "West", "East"],
    })

    result = get_dataset_overview(df)

    assert result["total_rows"] == 3
    assert result["total_columns"] == 2
    assert result["missing_cells"] == 1
    assert result["duplicate_rows"] == 0
    assert result["memory_usage_bytes"] > 0


def test_column_profile():
    df = pd.DataFrame({
        "Sales": [100, 200, None],
        "Region": ["East", "West", "East"],
    })

    result = get_column_profile(df)

    assert len(result) == 2
    assert list(result["Column"]) == ["Sales", "Region"]
    assert list(result["Missing Values"]) == [1, 0]
    assert list(result["Unique Values"]) == [2, 2]


def test_numerical_summary():
    df = pd.DataFrame({
        "Sales": [100, 200, 300],
        "Quantity": [1, 2, 3],
    })

    result = get_numerical_summary(df)

    assert "Sales" in result.index
    assert "Quantity" in result.index
    assert result.loc["Sales", "mean"] == 200
