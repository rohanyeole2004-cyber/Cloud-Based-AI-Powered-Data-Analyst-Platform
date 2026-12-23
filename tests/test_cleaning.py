
import pandas as pd

from app.analytics.cleaning import (
    get_data_quality_summary,
    get_missing_values_by_column,
    clean_dataset,
)


def test_data_quality_summary():
    df = pd.DataFrame({
        "Sales": [100, 200, None],
        "Region": ["East", "West", "East"],
    })

    result = get_data_quality_summary(df)

    assert result["total_rows"] == 3
    assert result["missing_cells"] == 1
    assert result["duplicate_rows"] == 0


def test_missing_values_by_column():
    df = pd.DataFrame({
        "Sales": [100, None, 300],
        "Region": ["East", None, "West"],
    })

    result = get_missing_values_by_column(df)

    assert result.loc["Sales", "Missing Values"] == 1
    assert result.loc["Region", "Missing Values"] == 1


def test_clean_dataset():
    df = pd.DataFrame({
        "Sales": [100, 200, 200, None],
        "Region": ["East", "West", "West", "North"],
    })

    result = clean_dataset(
        df,
        remove_duplicates=True,
        missing_action="Fill numeric missing values with column average",
    )

    assert len(result) == 3
    assert result["Sales"].isna().sum() == 0
    assert result.duplicated().sum() == 0
