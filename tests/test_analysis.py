import pandas as pd
import pytest

from app.analytics.analysis import (
    get_row_count,
    get_column_count,
    get_total_missing_values,
    get_column_average,
    get_column_maximum,
    get_column_minimum,
    get_column_total,
    get_grouped_analysis,
    get_top_group,
    get_top_n_groups,
    get_bottom_n_groups,
)


@pytest.fixture
def sample_df():
    return pd.DataFrame({
        "Product": ["Laptop", "Mobile", "Laptop", "Tablet"],
        "Sales": [1000, 500, 2000, 1500],
        "Profit": [200, 100, 400, 300],
    })


def test_row_count(sample_df):
    assert get_row_count(sample_df) == 4


def test_column_count(sample_df):
    assert get_column_count(sample_df) == 3


def test_missing_values(sample_df):
    assert get_total_missing_values(sample_df) == 0


def test_column_average(sample_df):
    assert get_column_average(sample_df, "Sales") == 1250


def test_column_maximum(sample_df):
    value, row = get_column_maximum(sample_df, "Sales")
    assert value == 2000


def test_column_minimum(sample_df):
    value, row = get_column_minimum(sample_df, "Sales")
    assert value == 500

def test_column_total(sample_df):
    assert get_column_total(sample_df, "Sales") == 5000


def test_grouped_analysis(sample_df):
    result = get_grouped_analysis(
        sample_df, "Product", "Sales", "sum"
    )
    assert result.loc[
        result["Product"] == "Laptop", "Sales"
    ].iloc[0] == 3000


def test_top_group(sample_df):
    top, result = get_top_group(
        sample_df, "Product", "Sales"
    )
    assert top["Product"] == "Laptop"


def test_top_n_groups(sample_df):
    result = get_top_n_groups(
        sample_df, "Product", "Sales", n=2
    )
    assert len(result) == 2
    assert result.iloc[0]["Product"] == "Laptop"


def test_bottom_n_groups(sample_df):
    result = get_bottom_n_groups(
        sample_df, "Product", "Sales", n=2
    )
    assert len(result) == 2
    assert result.iloc[0]["Product"] == "Mobile"