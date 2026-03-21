import streamlit as st
import json
import os
import pandas as pd
from datetime import datetime
from config import REPORT_OUTPUT_DIR

st.set_page_config(page_title="AI Test Automation Dashboard", layout="wide")

st.title("🚀 AI Mobile Test Automation Dashboard")
st.markdown("Monitor your test results and visual evidence in real-time.")

# Load Results
json_path = os.path.join(REPORT_OUTPUT_DIR, "execution_report.json")

if os.path.exists(json_path):
    with open(json_path, "r") as f:
        data = json.load(f)
    
    df = pd.DataFrame(data)
    
    # Stats
    col1, col2, col3 = st.columns(3)
    total = len(df)
    # Safely handle Status (lower case conversion just in case)
    passed = len(df[df['Status'].astype(str).str.lower() == 'pass']) if 'Status' in df.columns else len(df[df.get('status', pd.Series(dtype=str)).astype(str).str.lower() == 'pass'])
    failed = len(df[df['Status'].astype(str).str.lower() == 'fail']) if 'Status' in df.columns else len(df[df.get('status', pd.Series(dtype=str)).astype(str).str.lower() == 'fail'])
    
    col1.metric("Total Tests", total)
    col2.metric("Passed", passed, delta=f"{passed/total*100:.1f}%" if total > 0 else None)
    col3.metric("Failed", failed, delta=f"-{failed/total*100:.1f}%" if total > 0 else None, delta_color="inverse")

    # Filters
    status_filter = st.multiselect("Filter by Status", options=["pass", "fail", "PASS", "FAIL"], default=["pass", "fail", "PASS", "FAIL"])
    
    # Apply filter smartly
    if 'Status' in df.columns:
        filtered_df = df[df['Status'].astype(str).isin(status_filter) | df['Status'].astype(str).str.lower().isin([s.lower() for s in status_filter])]
    else:
        filtered_df = df[df.get('status', pd.Series(dtype=str)).astype(str).isin(status_filter)]

    # Result Table
    st.subheader("Latest Test Results")
    st.dataframe(filtered_df, use_container_width=True)

else:
    st.warning("No execution report found. Run the automation first to see data here.")

# Auto-refresh
st.button("🔄 Refresh Data")
