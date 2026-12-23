
import pandas as pd


def get_dataset_overview(df: pd.DataFrame) -> dict:
    """Return basic information about the dataset."""
    return {
        "total_rows": len(df),
        "total_columns": len(df.columns),
        "missing_cells": int(df.isna().sum().sum()),
        "duplicate_rows": int(df.duplicated().sum()),
        "memory_usage_bytes": int(df.memory_usage(deep=True).sum()),
    }


def get_column_profile(df: pd.DataFrame) -> pd.DataFrame:
    """Return data type, missing and unique value counts."""
    return pd.DataFrame({
        "Column": df.columns,
        "Data Type": [str(dtype) for dtype in df.dtypes],
        "Missing Values": df.isna().sum().values,
        "Unique Values": df.nunique().values,
    })


def get_numerical_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Return statistical summary of numerical columns."""
    return df.describe().T
