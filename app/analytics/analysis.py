
import pandas as pd


def get_row_count(df: pd.DataFrame) -> int:
    """Return total number of rows."""
    return len(df)


def get_column_count(df: pd.DataFrame) -> int:
    """Return total number of columns."""
    return len(df.columns)


def get_total_missing_values(df: pd.DataFrame) -> int:
    """Return total missing cells."""
    return int(df.isna().sum().sum())


def get_column_average(df: pd.DataFrame, column: str):
    """Calculate the average of a numerical column."""
    if column not in df.columns:
        raise ValueError(f"Column not found: {column}")

    if not pd.api.types.is_numeric_dtype(df[column]):
        raise TypeError(f"Column is not numerical: {column}")

    result = df[column].mean()

    if pd.isna(result):
        return None

    return float(result)


def get_column_maximum(df: pd.DataFrame, column: str):
    """Return the maximum value and matching rows."""
    if column not in df.columns:
        raise ValueError(f"Column not found: {column}")

    if not pd.api.types.is_numeric_dtype(df[column]):
        raise TypeError(f"Column is not numerical: {column}")

    if df[column].dropna().empty:
        return None, df.iloc[0:0].copy()

    max_value = df[column].max()
    matching_rows = df[df[column] == max_value].copy()

    return max_value, matching_rows


def get_column_minimum(df: pd.DataFrame, column: str):
    """Return the minimum value and matching rows."""
    if column not in df.columns:
        raise ValueError(f"Column not found: {column}")

    if not pd.api.types.is_numeric_dtype(df[column]):
        raise TypeError(f"Column is not numerical: {column}")

    if df[column].dropna().empty:
        return None, df.iloc[0:0].copy()

    min_value = df[column].min()
    matching_rows = df[df[column] == min_value].copy()

    return min_value, matching_rows


def get_column_total(df: pd.DataFrame, column: str):
    """Calculate the total of a numerical column."""
    if column not in df.columns:
        raise ValueError(f"Column not found: {column}")

    if not pd.api.types.is_numeric_dtype(df[column]):
        raise TypeError(f"Column is not numerical: {column}")

    if df[column].dropna().empty:
        return None

    return float(df[column].sum())
def get_grouped_analysis(
    df: pd.DataFrame,
    group_column: str,
    value_column: str,
    operation: str = "sum",
) -> pd.DataFrame:
    """Perform grouped numerical analysis."""

    if group_column not in df.columns:
        raise ValueError(f"Column not found: {group_column}")

    if value_column not in df.columns:
        raise ValueError(f"Column not found: {value_column}")

    if not pd.api.types.is_numeric_dtype(df[value_column]):
        raise TypeError(f"Column is not numerical: {value_column}")

    if operation not in ["sum", "mean", "count", "max", "min"]:
        raise ValueError("Unsupported operation")

    result = (
        df.groupby(group_column)[value_column]
        .agg(operation)
        .reset_index()
    )

    return result
def get_top_group(
    df: pd.DataFrame,
    group_column: str,
    value_column: str,
    operation: str = "sum",
):
    """Return the group with the highest calculated value."""

    result = get_grouped_analysis(
        df,
        group_column,
        value_column,
        operation,
    )

    if result.empty:
        return None, result

    top_row = result.loc[result[value_column].idxmax()]

    return top_row, result

def get_top_n_groups(
    df: pd.DataFrame,
    group_column: str,
    value_column: str,
    n: int = 5,
    operation: str = "sum",
) -> pd.DataFrame:
    """Return the top N groups."""
    result = get_grouped_analysis(
        df, group_column, value_column, operation
    )
    return result.nlargest(n, value_column).reset_index(drop=True)


def get_bottom_n_groups(
    df: pd.DataFrame,
    group_column: str,
    value_column: str,
    n: int = 5,
    operation: str = "sum",
) -> pd.DataFrame:
    """Return the bottom N groups."""
    result = get_grouped_analysis(
        df, group_column, value_column, operation
    )
    return result.nsmallest(n, value_column).reset_index(drop=True)