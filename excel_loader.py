import pandas as pd

def find_column(df_columns, aliases):
    """Finds a column name in the dataframe that matches any of the aliases."""
    for alias in aliases:
        for col in df_columns:
            # Normalize column names: trim whitespace, lower case, replace underscores/dashes with spaces
            norm_col = str(col).strip().lower().replace("_", " ").replace("-", " ")
            norm_alias = str(alias).strip().lower().replace("_", " ").replace("-", " ")
            if norm_col == norm_alias:
                return col
    return None

def load_testcases(path):
    df = pd.read_excel(path)
    cols = df.columns

    # Map required columns with common aliases
    id_col = find_column(cols, ["Test Case ID", "TC ID", "TEST_CASE_ID", "ID", "TestID", "Case ID"])
    step_col = find_column(cols, ["Test Steps", "Steps", "Step Description", "TEST_STEPS", "Action", "Description"])
    expected_col = find_column(cols, ["Expected Result", "Expected", "EXPECTED_RESULT", "Result", "Requirement"])

    if not all([id_col, step_col, expected_col]):
        missing = []
        if not id_col: missing.append("Test Case ID")
        if not step_col: missing.append("Test Steps")
        if not expected_col: missing.append("Expected Result")
        raise ValueError(f"Excel is missing required columns. Could not find: {', '.join(missing)}\nAvailable columns: {list(cols)}")

    # Map optional columns
    module_col = find_column(cols, ["Module", "Feature", "Area"])
    scenario_col = find_column(cols, ["Test Scenario", "Scenario", "Summary"])
    data_col = find_column(cols, ["Test Data", "Data", "Input", "Value"])

    test_steps = []
    for _, row in df.iterrows():
        test_steps.append({
            "test_id": str(row[id_col]),
            "step": str(row[step_col]),
            "expected": str(row[expected_col]),
            "module": str(row[module_col]) if module_col and pd.notna(row[module_col]) else "Unknown",
            "scenario": str(row[scenario_col]) if scenario_col and pd.notna(row[scenario_col]) else "Unknown",
            "data": str(row[data_col]) if data_col and pd.notna(row[data_col]) else ""
        })
    
    return test_steps