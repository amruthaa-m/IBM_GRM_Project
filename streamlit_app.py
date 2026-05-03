import streamlit as st
import pandas as pd
import os
import tempfile
from pathlib import Path
from datetime import datetime

st.set_page_config(
    page_title="Utilization Report Analyzer for Missing Compliance Checkpoints",
    page_icon=""
)


THRESHOLD = 50


def _normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df.columns = df.columns.str.strip()
    return df


def _find_col(df: pd.DataFrame, candidates):
    lc_map = {c.lower(): c for c in df.columns}

    for cand in candidates:
        if cand.lower() in lc_map:
            return lc_map[cand.lower()]

    for key in lc_map:
        for cand in candidates:
            if "".join(key.split()) == "".join(cand.lower().split()):
                return lc_map[key]

    raise ValueError(
        f"None of the candidate columns found: {candidates}. Available columns: {list(df.columns)}"
    )


def _prepare_completion_date_columns(df: pd.DataFrame, col_date: str) -> pd.DataFrame:
    """
    Completion Date can contain values like YYYY-MM-DDTHH:MM:SS.
    Convert it to string, split on T, and keep separate date/time columns.
    """
    df = df.copy()

    completion_as_string = df[col_date].astype(str).str.strip()
    split_values = completion_as_string.str.split("T", n=1, expand=True)

    df["Completion Date Parsed"] = split_values[0]

    if split_values.shape[1] > 1:
        df["Completion Time Parsed"] = split_values[1]
    else:
        df["Completion Time Parsed"] = ""

    df["Completion Date Parsed"] = pd.to_datetime(
        df["Completion Date Parsed"], errors="coerce"
    ).dt.date.astype(str)

    df = df[df["Completion Date Parsed"].notna()]
    df = df[df["Completion Date Parsed"] != "NaT"]

    return df


def process_student_data(input_file: str, output_dir: str) -> dict:
    os.makedirs(output_dir, exist_ok=True)

    suffix = Path(input_file).suffix.lower()
    if suffix in [".xlsx", ".xls"]:
        df = pd.read_excel(input_file, engine="openpyxl")
    else:
        raise ValueError("Unsupported file type. Please upload .xlsx or .xls files.")

    df = _normalize_columns(df)

    try:
        col_transcript = _find_col(df, ["Transcript status"])
    except ValueError:
        col_transcript = None

    col_email = _find_col(df, ["Learner Email Address", "Learner Email", "Email"])
    col_date = _find_col(df, ["Completion Date", "Completed date"])
    col_duration = _find_col(df, ["Learning activity - Duration"])

    if col_transcript:
        df[col_transcript] = df[col_transcript].astype(str).str.lower().str.strip()
        df = df[df[col_transcript] == "completed"]

    df[col_email] = df[col_email].astype(str).str.lower().str.strip()
    df = df[df[col_email].notna()]
    df = df[df[col_email] != ""]
    df = df[df[col_email] != "nan"]

    df[col_duration] = pd.to_numeric(df[col_duration], errors="coerce").fillna(0)

    # Courses/learning activities with duration 0 must be skipped from the analysis.
    df = df[df[col_duration] > 0]

    df = _prepare_completion_date_columns(df, col_date)

    total_unique_emails = df[col_email].nunique()

    daily_counts = (
        df.groupby([col_email, "Completion Date Parsed"])
        .size()
        .reset_index(name="Activity Count")
    )

    suspicious_daily_counts = daily_counts[daily_counts["Activity Count"] > THRESHOLD].copy()

    suspicious_emails = (
        suspicious_daily_counts[[col_email]]
        .drop_duplicates()
        .rename(columns={col_email: "Learner Email Address"})
        .sort_values("Learner Email Address")
        .reset_index(drop=True)
    )

    unique_suspicious_emails = suspicious_emails["Learner Email Address"].nunique()

    suspicious_rate = (
        (unique_suspicious_emails / total_unique_emails) * 100
        if total_unique_emails > 0
        else 0
    )

    summary_df = pd.DataFrame(
        {
            "Metric": [
                "Total unique emails analyzed",
                "Unique suspicious emails",
                "Suspicious rate %",
                "Activity threshold per email per day",
                "Duration 0 activities skipped",
            ],
            "Value": [
                total_unique_emails,
                unique_suspicious_emails,
                round(suspicious_rate, 2),
                f"> {THRESHOLD}",
                "Yes",
            ],
        }
    )

    output_file = os.path.join(output_dir, "suspicious_email_summary.xlsx")

    with pd.ExcelWriter(output_file, engine="openpyxl") as writer:
        summary_df.to_excel(writer, sheet_name="Summary", index=False)
        suspicious_emails.to_excel(writer, sheet_name="Suspicious Emails", index=False)

    return {
        "output_file": output_file,
        "total_unique_emails": total_unique_emails,
        "unique_suspicious_emails": unique_suspicious_emails,
        "suspicious_rate": suspicious_rate,
    }


# Streamlit UI

st.title("Utilization Report Analyzer for Missing Compliance Checkpoints")

st.write(
    "Upload an `.xlsx` utilization report. Results are provided as an excel for download. "
    # "that completed more than 50 valid learning activities in a single day. "
    # "Learning activities with duration 0 are skipped from the analysis."
)

if "analysis_result" not in st.session_state:
    st.session_state.analysis_result = None

if "excel_data" not in st.session_state:
    st.session_state.excel_data = None

uploaded = st.file_uploader("Choose dataset file", type=["xlsx", "xls"])

if uploaded is not None:
    st.success(f"File received: {uploaded.name}")

    if st.button("Run Analysis"):
        with st.spinner("Running analysis..."):
            with tempfile.TemporaryDirectory() as tmpdir:
                input_path = os.path.join(tmpdir, uploaded.name)
                with open(input_path, "wb") as f:
                    f.write(uploaded.getbuffer())

                output_dir = os.path.join(tmpdir, "output")

                try:
                    result = process_student_data(input_path, output_dir)

                    with open(result["output_file"], "rb") as f:
                        excel_data = f.read()

                    st.session_state.analysis_result = result
                    st.session_state.excel_data = excel_data

                except Exception as e:
                    st.error(f"Processing failed: {e}")
                    st.session_state.analysis_result = None
                    st.session_state.excel_data = None

if st.session_state.analysis_result is not None:
    result = st.session_state.analysis_result

    st.success("Processing complete.")

    col1, col2, col3 = st.columns(3)
    col1.metric(
        "Total Unique Emails",
        result["total_unique_emails"],
    )
    col2.metric(
        "Unique Suspicious Emails",
        result["unique_suspicious_emails"],
    )
    col3.metric(
        "Suspicious Rate",
        f"{result['suspicious_rate']:.2f}%",
    )

    if result["unique_suspicious_emails"] > 0:
        st.download_button(
            label="Download suspicious email summary Excel",
            data=st.session_state.excel_data,
            file_name="suspicious_email_summary.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
    else:
        st.info(
            "No unique learner emails crossed the threshold of more than 50 valid activities in a single day."
        )