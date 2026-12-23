import io
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from app.storage.blob_storage import upload_file

from app.analytics.cleaning import (
    clean_dataset,
    get_data_quality_summary,
    get_missing_values_by_column,
)

from app.analytics.profiling import (
    get_dataset_overview,
    get_column_profile,
    get_numerical_summary,
)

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
st.set_page_config(
    page_title="AI Data Analyst Platform",
    page_icon="📊",
    layout="wide",
)

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

DATA_FILE = DATA_DIR / "current_dataset.pkl"
NAME_FILE = DATA_DIR / "current_filename.txt"

st.title("📊 Cloud-Based AI-Powered Data Analyst Platform")
st.caption("Upload • Explore • Analyze • Visualize")

# Restore the last successfully saved dataset
if "df" not in st.session_state:
    st.session_state["df"] = None
    st.session_state["filename"] = None

    if DATA_FILE.exists():
        try:
            st.session_state["df"] = pd.read_pickle(DATA_FILE)
            if NAME_FILE.exists():
                st.session_state["filename"] = NAME_FILE.read_text(
                    encoding="utf-8"
                )
        except Exception as error:
            st.warning(f"Could not restore the saved dataset: {error}")

uploaded_file = st.file_uploader(
    "Upload a CSV or Excel file",
    type=["csv", "xlsx", "xls"],
    key="dataset_uploader",
)

if uploaded_file is not None:
    try:
        if uploaded_file.name.lower().endswith(".csv"):
            new_df = pd.read_csv(io.BytesIO(uploaded_file.getvalue()))
        else:
            new_df = pd.read_excel(io.BytesIO(uploaded_file.getvalue()))

        if new_df.empty or len(new_df.columns) == 0:
            st.error("The uploaded file is empty.")
        else:
            # Save to session and local disk
            st.session_state["df"] = new_df
            st.session_state["filename"] = uploaded_file.name
            new_df.to_pickle(DATA_FILE)
            NAME_FILE.write_text(uploaded_file.name, encoding="utf-8")
            # Upload dataset to Blob Storage
            blob_url = upload_file(
                uploaded_file.name,
                uploaded_file.getvalue()
            )
            st.success(f"Loaded successfully: {uploaded_file.name}")

    except Exception as error:
        st.error(f"Could not read the file: {error}")

df = st.session_state.get("df")

if df is None:
    st.info("Upload a CSV or Excel file to begin.")
else:
    st.success(f"Current dataset: {st.session_state['filename']}")

    tabs = st.tabs([
    "Preview",
    "Profile",
    "Charts",
    "Data Cleaning",
    "Group By Analysis",
    "Ask Data",
])

    with tabs[0]:
        st.subheader("Dataset Preview")
        st.write(f"Rows: {len(df):,} | Columns: {len(df.columns):,}")
        st.dataframe(df, width="stretch")

        st.download_button(
            "Download current dataset as CSV",
            data=df.to_csv(index=False).encode("utf-8"),
            file_name="analyzed_dataset.csv",
            mime="text/csv",
        )


    with tabs[1]:
        st.subheader("Data Profile")

        # Dataset overview
        overview = get_dataset_overview(df)

        col1, col2, col3 = st.columns(3)
        col1.metric("Rows", f"{overview['total_rows']:,}")
        col2.metric("Columns", f"{overview['total_columns']:,}")
        col3.metric("Missing cells", f"{overview['missing_cells']:,}")

        st.write("Column data types")
        types_df = get_column_profile(df)
        st.dataframe(types_df, width="stretch")

        st.subheader("Numerical Summary")
        numerical_summary = get_numerical_summary(df)
        st.dataframe(numerical_summary, width="stretch")


    with tabs[2]:
        st.subheader("Interactive Charts")
        numeric_cols = df.select_dtypes(include="number").columns.tolist()

        if not numeric_cols:
            st.info("No numerical columns were found for charting.")
        else:
            selected_col = st.selectbox(
                "Choose a numerical column",
                numeric_cols,
            )
            fig = px.histogram(
                df,
                x=selected_col,
                title=f"Distribution of {selected_col}",
            )
            st.plotly_chart(fig, width="stretch")


    with tabs[3]:
        st.subheader("🧹 Data Cleaning")
        st.write("Check and clean your uploaded dataset.")

        quality = get_data_quality_summary(df)

        col1, col2, col3 = st.columns(3)
        col1.metric("Total Rows", f"{quality['total_rows']:,}")
        col2.metric("Duplicate Rows", f"{quality['duplicate_rows']:,}")
        col3.metric("Missing Cells", f"{quality['missing_cells']:,}")

        st.subheader("Missing Values by Column")
        missing_df = get_missing_values_by_column(df)
        st.dataframe(missing_df, width="stretch")

        st.subheader("Cleaning Options")

        remove_duplicates = st.checkbox(
            "Remove duplicate rows",
            value=True,
        )

        missing_action = st.selectbox(
            "How should missing values be handled?",
            [
                "Keep missing values",
                "Remove rows containing missing values",
                "Fill numeric missing values with column average",
                "Fill missing values with 0 or 'Unknown'",
            ],
        )

        if st.button("Clean Data", type="primary"):
            cleaned_df = clean_dataset(
                df,
                remove_duplicates=remove_duplicates,
                missing_action=missing_action,
            )

            st.session_state["cleaned_df"] = cleaned_df

            st.success("Data cleaning completed!")
            st.write(f"Original rows: {len(df):,}")
            st.write(f"Cleaned rows: {len(cleaned_df):,}")
            st.write(f"Rows removed: {len(df) - len(cleaned_df):,}")

            st.dataframe(cleaned_df, width="stretch")

            st.download_button(
                "Download Cleaned CSV",
                data=cleaned_df.to_csv(index=False).encode("utf-8"),
                file_name="cleaned_dataset.csv",
                mime="text/csv",
            )


               
    with tabs[4]:
        st.subheader("Group By Analysis")

        st.write(
            "Analyze numerical values by category, region, or product."
        )

        group_column = st.selectbox(
            "Select Group Column",
            df.columns.tolist(),
            key="group_column",
        )

        numeric_columns = df.select_dtypes(
            include="number"
        ).columns.tolist()

        if numeric_columns:
            value_column = st.selectbox(
                "Select Numerical Column",
                numeric_columns,
                key="group_value_column",
            )

            operation = st.selectbox(
                "Select Operation",
                ["sum", "mean", "count", "max", "min"],
                key="group_operation",
            )

            if st.button("Run Group Analysis"):
                result = get_grouped_analysis(
                    df,
                    group_column,
                    value_column,
                    operation,
                )

                st.subheader("Analysis Result")
                st.dataframe(result, width="stretch")

                st.bar_chart(
                    result.set_index(group_column)
                )
        else:
            st.warning("No numerical columns found.")

    with tabs[5]:
        st.subheader("Ask Data")
        st.info(
            "Answers are calculated from your dataset. "
            "This version does not use an AI model yet."
        )

        user_question = st.text_input(
            "Ask a question about your dataset",
            placeholder="Example: What is the average sales?",
            key="user_question_input",
        )

        if st.button("Analyze Question"):
            question = user_question.strip().lower()

            if not question:
                st.warning("Please type a question first.")

            else:
                numeric_cols = df.select_dtypes(
                    include="number"
                ).columns.tolist()

                group_words = ["by", "per", "each"]

                group_columns = [
                    col for col in df.columns
                    if not pd.api.types.is_numeric_dtype(df[col])
                    and col.lower() in question
                ]

                value_columns = [
                    col for col in numeric_cols
                    if col.lower() in question
                ]
                if "top" in question or "bottom" in question:
                    is_bottom = "bottom" in question
                    top_n = 5

                    for number in [3, 5, 10, 20]:
                        keyword = "bottom" if is_bottom else "top"
                        if f"{keyword} {number}" in question:
                            top_n = number
                            break

                    group_column = next(
                        (
                            col for col in df.columns
                            if (
                                col.lower() in question
                                or (
                                    col.lower().endswith("y")
                                    and col.lower()[:-1] + "ies" in question
                                )
                                or (
                                    not col.lower().endswith("y")
                                    and col.lower() + "s" in question
                                )
                            )
                            and not pd.api.types.is_numeric_dtype(df[col])
                        ),
                        None,
                    )
                    value_column = next(
                        (
                            col for col in numeric_cols
                            if col.lower() in question
                        ),
                        None,
                    )

                    
                    if group_column and value_column:
                        if is_bottom:
                            result = get_bottom_n_groups(
                                df,
                                group_column,
                                value_column,
                                n=top_n,
                                operation="sum",
                            )
                        else:
                            result = get_top_n_groups(
                                df,
                                group_column,
                                value_column,
                                n=top_n,
                                operation="sum",
                            )

                        analysis_type = "Bottom" if is_bottom else "Top"

                        st.success(
                            f"{analysis_type} {top_n} {group_column} by Total {value_column}"
                        )

                        st.dataframe(result, width="stretch")

                        st.bar_chart(
                            result.set_index(group_column)
                        )

                    else:
                        st.warning(
                            "Please mention a group column and a numerical "
                            "column. Example: Show top 5 Regions by Profit."
                        )
                elif (
                    any(word in question.split() for word in group_words)
                    and group_columns
                    and value_columns
                ):
                    group_column = group_columns[-1]
                    value_column = value_columns[0]

                    if "average" in question or "mean" in question:
                        operation = "mean"
                    elif any(word in question for word in ["maximum", "highest", "max"]):
                        operation = "max"
                    elif any(word in question for word in ["minimum", "lowest", "min"]):
                        operation = "min"
                    elif "count" in question:
                        operation = "count"
                    else:
                        operation = "sum"

                    result = get_grouped_analysis(
                        df,
                        group_column,
                        value_column,
                        operation,
                    )

                    st.success(
                        f"{operation.title()} of {value_column} "
                        f"grouped by {group_column}"
                    )

                    st.dataframe(result, width="stretch")
                    st.bar_chart(result.set_index(group_column))

                elif "column name" in question or "column names" in question:
                    st.write("**Column names:**")
                    st.write(df.columns.tolist())

                elif "row" in question and not any(
                    word in question
                    for word in ["highest", "maximum", "max", "lowest", "minimum", "min"]
                ):
                    rows = get_row_count(df)
                    st.success(f"Verified result: {rows:,} rows")

                elif "column" in question:
                    columns = get_column_count(df)
                    st.success(f"Verified result: {columns:,} columns")

                elif "missing" in question:
                    missing = df.isna().sum().rename(
                        "Missing values"
                    ).to_frame()

                    st.dataframe(missing, width="stretch")

                    total_missing = get_total_missing_values(df)
                    st.write(f"**Total missing cells:** {total_missing:,}")

                elif "average" in question or "mean" in question:
                    if not numeric_cols:
                        st.warning("This dataset has no numerical columns.")
                    else:
                        matching_cols = [
                            col for col in numeric_cols
                            if col.lower() in question
                        ]

                        if matching_cols:
                            selected = matching_cols[0]
                        else:
                            selected = st.selectbox(
                                "Choose the numerical column",
                                numeric_cols,
                                key="ask_data_average_column",
                            )

                        avg = get_column_average(df, selected)

                        if avg is None:
                            st.warning("No valid numeric values found.")
                        else:
                            st.success(
                                f"Verified average of {selected}: {avg:,.4f}"
                            )

                elif any(
                    word in question
                    for word in ["highest", "maximum", "max"]
                ):
                    matching_cols = [
                        col for col in numeric_cols
                        if col.lower() in question
                    ]

                    if matching_cols:
                        selected = matching_cols[0]
                        max_value, result = get_column_maximum(df, selected)

                        if max_value is None:
                            st.warning("No valid numeric values found.")
                        else:
                            st.success(
                                f"Highest {selected}: {max_value:,.2f}"
                            )
                            st.dataframe(result, width="stretch")
                    else:
                        st.info(
                            "Mention a numerical column name, "
                            "for example: Which row has the highest Sales?"
                        )

                elif any(
                    word in question
                    for word in ["lowest", "minimum", "min"]
                ):
                    matching_cols = [
                        col for col in numeric_cols
                        if col.lower() in question
                    ]

                    if matching_cols:
                        selected = matching_cols[0]
                        min_value, result = get_column_minimum(df, selected)

                        if min_value is None:
                            st.warning("No valid numeric values found.")
                        else:
                            st.success(
                                f"Lowest {selected}: {min_value:,.2f}"
                            )
                            st.dataframe(result, width="stretch")
                    else:
                        st.info(
                            "Mention a numerical column name, "
                            "for example: What is the lowest Sales?"
                        )

                elif "total" in question or "sum" in question:
                    matching_cols = [
                        col for col in numeric_cols
                        if col.lower() in question
                    ]

                    if matching_cols:
                        selected = matching_cols[0]
                        total = get_column_total(df, selected)

                        if total is None:
                            st.warning("No valid numeric values found.")
                        else:
                            st.success(
                                f"Total {selected}: {total:,.2f}"
                            )
                    else:
                        st.info(
                            "Mention a numerical column name, "
                            "for example: What is the total Sales?"
                        )

                else:
                    st.info(
                        "Try questions about rows, columns, column names, "
                        "missing values, averages, highest, lowest, total, "
                        "or grouped analysis."
                    )

