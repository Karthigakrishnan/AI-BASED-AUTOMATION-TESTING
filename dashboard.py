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
    passed = len(df[df['status'] == 'pass'])
    failed = len(df[df['status'] == 'fail'])
    
    col1.metric("Total Tests", total)
    col2.metric("Passed", passed, delta=f"{passed/total*100:.1f}%" if total > 0 else None)
    col3.metric("Failed", failed, delta=f"-{failed/total*100:.1f}%" if total > 0 else None, delta_color="inverse")

    # Filters
    status_filter = st.multiselect("Filter by Status", options=["pass", "fail"], default=["pass", "fail"])
    filtered_df = df[df['status'].isin(status_filter)]

    # Result Table
    st.subheader("Latest Test Results")
    st.dataframe(filtered_df, use_container_width=True)

    # Gallery for Screenshots
    st.subheader("Visual Evidence (Screenshots)")
    
    # Show only entries with screenshots
    screenshot_entries = [d for d in data if d.get('screenshot') and os.path.exists(d['screenshot'])]
    
    if screenshot_entries:
        for entry in screenshot_entries:
            with st.expander(f"{entry['test_id']} - {entry['step']} ({entry['status']})"):
                st.image(entry['screenshot'], caption=f"Action: {entry['step']}")
                st.write(f"Timestamp: {entry['timestamp']}")
    else:
        st.info("No screenshots found yet for the recent runs.")

else:
    st.warning("No execution report found. Run the automation first to see data here.")

# Auto-refresh
st.button("🔄 Refresh Data")
