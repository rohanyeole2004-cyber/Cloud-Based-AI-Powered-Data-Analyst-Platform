
import pandas as pd


def get_data_quality_summary(df: pd.DataFrame) -> dict:
    """Return basic data quality information."""
    return {
        "total_rows": len(df),
        "duplicate_rows": int(df.duplicated().sum()),
        "missing_cells": int(df.isna().sum().sum()),
    }


def get_missing_values_by_column(df: pd.DataFrame) -> pd.DataFrame:
    """Return missing value counts for each column."""
    return df.isna().sum().rename("Missing Values").to_frame()


def clean_dataset(
    df: pd.DataFrame,
    remove_duplicates: bool = True,
    missing_action: str = "Keep missing values",
) -> pd.DataFrame:
    """Clean a copy of the dataset using the selected options."""

    cleaned_df = df.copy()

    if remove_duplicates:
        cleaned_df = cleaned_df.drop_duplicates()

    if missing_action == "Remove rows containing missing values":
        cleaned_df = cleaned_df.dropna()

    elif missing_action == "Fill numeric missing values with column average":
        numeric_columns = cleaned_df.select_dtypes(
            include="number"
        ).columns

        for column in numeric_columns:
            if cleaned_df[column].isna().any():
                average = cleaned_df[column].mean()

                if pd.notna(average):
                    cleaned_df[column] = cleaned_df[column].fillna(average)

    elif missing_action == "Fill missing values with 0 or 'Unknown'":
        for column in cleaned_df.columns:
            fill_value = (
                0
                if pd.api.types.is_numeric_dtype(cleaned_df[column])
                else "Unknown"
            )
            cleaned_df[column] = cleaned_df[column].fillna(fill_value)

    elif missing_action != "Keep missing values":
        raise ValueError(f"Unsupported missing value action: {missing_action}")

    return cleaned_df
