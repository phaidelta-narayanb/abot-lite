import streamlit as st
import requests
import pandas as pd
import json
from abot_webapp.config import settings

st.set_page_config(page_title="Abot", page_icon="🤖", layout="wide")

# CSS with forced consistent font sizes
st.markdown(
    """
<style>
    /* Dark background with white text */
    .stApp {
        background-color: #000000 !important;
        color: #ffffff !important;
    }
    
    .main .block-container {
        background-color: #000000 !important;
        color: #ffffff !important;
    }
    
    /* All text white */
    h1, h2, h3, h4, h5, h6, p, div, span, label {
        color: #ffffff !important;
    }
    
    /* Force consistent metric card sizing */
    .stMetric {
        background: #333333 !important;
        color: #ffffff !important;
        border: 1px solid #666666 !important;
        border-radius: 8px;
        padding: 0.75rem;
        min-height: 80px;
    }
    
    /* Force consistent label font size */
    .stMetric label,
    .stMetric [data-testid="metric-label"],
    .stMetric div:first-child {
        color: #ffffff !important;
        font-size: 0.85rem !important;
        font-weight: 500 !important;
        white-space: nowrap !important;
        overflow: hidden !important;
        text-overflow: ellipsis !important;
        line-height: 1.2 !important;
    }
    
    /* Force consistent value font size */
    .stMetric [data-testid="metric-value"],
    .stMetric div:last-child,
    .stMetric > div > div:last-child {
        color: #ffffff !important;
        font-size: 1.2rem !important;
        font-weight: 600 !important;
        word-wrap: break-word !important;
        overflow-wrap: break-word !important;
        line-height: 1.3 !important;
    }
    
    /* Column names with consistent sizing */
    .column-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
        gap: 6px;
        margin: 12px 0;
    }
    
    .column-item {
        background: #333333 !important;
        color: #ffffff !important;
        padding: 8px 10px;
        border: 1px solid #666666;
        border-radius: 4px;
        font-family: monospace;
        font-size: 0.85rem !important;
        font-weight: 500 !important;
        word-wrap: break-word;
        overflow-wrap: break-word;
        line-height: 1.2;
        text-align: center;
    }
    
    /* Section headers */
    h3 {
        font-size: 1.3rem !important;
        font-weight: 600 !important;
        margin-bottom: 1rem !important;
    }
    
    /* Force all metric container text to be consistent */
    .stMetric * {
        font-family: inherit !important;
    }
    
    /* Other elements */
    .info-card {
        background: #333333 !important;
        color: #ffffff !important;
        padding: 1rem;
        border: 1px solid #666666;
        border-radius: 8px;
        font-size: 0.9rem;
    }
    
    .stButton button {
        color: #ffffff !important;
        background-color: #0066cc !important;
        border: none !important;
        font-size: 0.9rem !important;
    }
    
    .stDataFrame {
        background-color: #333333 !important;
        color: #ffffff !important;
        font-size: 0.85rem !important;
    }
</style>
""",
    unsafe_allow_html=True,
)


def call_upload_api(uploaded_file):
    """Send file to FastAPI upload endpoint"""
    try:
        files = {
            "file": (uploaded_file.name, uploaded_file.getvalue(), uploaded_file.type)
        }
        response = requests.post(f"{settings.api_base_url}/upload/", files=files)

        if response.status_code == 200:
            return response.json(), None
        else:
            return None, f"API Error: {response.status_code} - {response.text}"
    except requests.exceptions.RequestException as e:
        return None, f"Connection Error: {str(e)}"


def display_results(api_response):
    """Display results in 2 main sections: File Info and Analysis"""

    st.success("Analysis Complete")

    # Two-column layout for main sections
    left_col, right_col = st.columns([1, 1], gap="large")

    with left_col:
        # Section 1: File Information
        st.markdown("### File Information")
        file_info = api_response.get("file_info", {})

        if file_info:
            info_row1_col1, info_row1_col2 = st.columns(2)
            info_row2_col1, info_row2_col2 = st.columns(2)

            with info_row1_col1:
                filename = file_info.get("original_name", "Unknown")
                display_name = filename[:18] + "..." if len(filename) > 18 else filename
                st.metric("File Name", display_name)

            with info_row1_col2:
                size_bytes = file_info.get("size_bytes", 0)
                if size_bytes < 1024 * 1024:  # Less than 1MB
                    size_kb = size_bytes / 1024
                    st.metric("Size", f"{size_kb:.1f} KB")
                else:
                    size_mb = size_bytes / (1024 * 1024)
                    st.metric("Size", f"{size_mb:.1f} MB")

            with info_row2_col1:
                filename = file_info.get("original_name", "")
                if filename.lower().endswith((".xlsx", ".xls")):
                    file_type = "Excel"
                elif filename.lower().endswith(".csv"):
                    file_type = "CSV"
                else:
                    file_type = "Unknown"
                st.metric("Type", file_type)

            with info_row2_col2:
                st.metric("Status", "Processed")

    with right_col:
        # Section 2: Analysis (everything analysis-related)
        st.markdown("### Analysis")

        # Extract analysis data
        rows = None
        columns = None
        column_names = []

        if "analysis" in api_response:
            rows = api_response["analysis"].get("rows")
            columns = api_response["analysis"].get("columns")
            column_names = api_response["analysis"].get("column_names", [])
        elif "dataframe_info" in api_response:
            rows = api_response["dataframe_info"].get("rows")
            columns = api_response["dataframe_info"].get("columns")
            column_names = api_response["dataframe_info"].get("column_names", [])

        # Data summary metrics
        analysis_col1, analysis_col2 = st.columns(2)

        with analysis_col1:
            if rows is not None:
                st.metric("Rows", f"{rows:,}")
            else:
                st.metric("Rows", "N/A")

        with analysis_col2:
            if columns is not None:
                st.metric("Columns", columns)
            else:
                st.metric("Columns", "N/A")

        # Column names (under analysis section)
        if column_names:
            st.markdown("**Column Names:**")
            st.markdown(
                f"""
            <div class="column-grid">
                {" ".join([f'<div class="column-item">{col}</div>' for col in column_names])}
            </div>
            """,
                unsafe_allow_html=True,
            )

        # Data preview (under analysis section)
        sample_data = None
        if "analysis" in api_response:
            sample_data = api_response["analysis"].get("sample_data", [])
        elif "sample_data" in api_response:
            sample_data = api_response["sample_data"]

        if sample_data:
            st.markdown("**Data Preview:**")
            df_preview = pd.DataFrame(sample_data)
            st.dataframe(
                df_preview, use_container_width=True, height=200, hide_index=True
            )

            # Quick insights (under analysis section)
            insight_col1, insight_col2, insight_col3 = st.columns(3)

            with insight_col1:
                numeric_cols = df_preview.select_dtypes(include=["number"]).columns
                st.metric("Numeric", len(numeric_cols))

            with insight_col2:
                text_cols = df_preview.select_dtypes(include=["object"]).columns
                st.metric("Text", len(text_cols))

            with insight_col3:
                missing_data = df_preview.isnull().sum().sum()
                st.metric("Missing", missing_data)

    # Technical details (full width at bottom)
    with st.expander("Technical Details"):
        st.json(api_response)


def main():
    # Centered header
    st.markdown(
        """
    <div style="text-align: center; margin-bottom: 3rem;">
        <h1 style="margin-bottom: 8px; color: #ffffff;">🤖 Abot</h1>
        <h3 style="color: #cccccc; font-weight: 400; margin-top: 0;">AI-Powered Data Analysis</h3>
    </div>
    """,
        unsafe_allow_html=True,
    )

    # Two-column layout for main content
    left_col, right_col = st.columns([2, 1], gap="large")

    with left_col:
        # Upload section
        st.markdown("### Upload Your Data")

        uploaded_file = st.file_uploader(
            "Choose file",
            type=["xlsx", "xls", "csv"],
            help="Excel (.xlsx, .xls) or CSV files up to 50MB",
            label_visibility="collapsed",
        )

        if uploaded_file is not None:
            # File ready info
            file_size_mb = uploaded_file.size / (1024 * 1024)

            st.markdown(
                f"""
            <div class="info-card">
                <strong>{uploaded_file.name}</strong><br>
                Size: {file_size_mb:.1f} MB • Ready for analysis
            </div>
            """,
                unsafe_allow_html=True,
            )

            # Analysis button
            if st.button("Analyze Data", type="primary", use_container_width=True):
                with st.spinner("Processing your data..."):
                    result, error = call_upload_api(uploaded_file)

                    if error:
                        st.error(f"Analysis failed: {error}")
                        if "API Error" in error:
                            st.info("Start backend: `make dev-api`")
                    else:
                        display_results(result)
        else:
            # How it works
            st.markdown("#### How It Works")

            step_col1, step_col2, step_col3 = st.columns(3)

            with step_col1:
                st.markdown("""
                **1. Upload**  
                Select your Excel or CSV file
                """)

            with step_col2:
                st.markdown("""
                **2. Analyze**  
                Abot processes your data automatically
                """)

            with step_col3:
                st.markdown("""
                **3. Insights**  
                Review structure and preview data
                """)

    with right_col:
        # System status
        st.markdown("### System Status")

        try:
            response = requests.get(f"{settings.api_base_url}/health", timeout=2)
            if response.status_code == 200:
                st.success("Backend Online")
            else:
                st.error("Backend Error")
        except:
            st.error("Backend Offline")
            st.code("make dev-api")

        # Features list
        st.markdown("### Features")
        st.markdown("""
        - **Smart Parsing** - Handles messy Excel files
        - **Data Validation** - Checks data quality
        - **Column Detection** - Identifies data types
        - **Quick Preview** - See your data instantly
        """)


if __name__ == "__main__":
    main()
