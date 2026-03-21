import pandas as pd
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def find_column(df_columns, aliases):
    """
    Finds a column name in the dataframe that matches any of the aliases.
    Uses semantic matching with normalization.
    """
    for alias in aliases:
        for col in df_columns:
            # Normalize column names: trim whitespace, lower case, replace underscores/dashes with spaces
            norm_col = str(col).strip().lower().replace("_", " ").replace("-", " ")
            norm_alias = str(alias).strip().lower().replace("_", " ").replace("-", " ")
            if norm_col == norm_alias:
                return col
    return None

def load_testcases(path):
    """
    Load test cases from Excel with intelligent column mapping to standard schema.
    
    Standard Schema:
    - test_case_id: Unique identifier for the test case
    - step: Step number/sequence
    - action: The action to perform
    - element: UI element identifier
    - input: Test data or input to provide
    - expected_result: Expected outcome
    
    Returns:
        List of dictionaries normalized to the standard schema
    """
    try:
        df = pd.read_excel(path)
        logger.info(f"Loaded Excel file with {len(df)} rows")
    except Exception as e:
        logger.error(f"Failed to load Excel file: {e}")
        raise
    
    cols = df.columns
    logger.info(f"Available columns: {list(cols)}")

    # Map TEST_CASE_ID column with all possible variations
    test_case_id_col = find_column(cols, [
        "Test Case ID", "TestCaseID", "TC_ID", "Case ID", "ID", 
        "TestID", "TC ID", "Test ID", "CaseID", "Scenario ID", "ScenarioID"
    ])
    
    # Map STEP column with all possible variations
    step_col = find_column(cols, [
        "Step", "Step Number", "Sequence", "Step No", "StepNo",
        "Seq", "Step ID", "StepID", "Sequence Number", "#"
    ])
    
    # Map ACTION column with all possible variations
    action_col = find_column(cols, [
        "Action", "Operation", "Command", "Test Action", "Activity",
        "Action Type", "ActionType", "Operation Type", "Action Name"
    ])
    
    # Map ELEMENT column with all possible variations
    element_col = find_column(cols, [
        "Element", "UI Element", "Object", "Screen", "Element/Screen",
        "UIElement", "Control", "Component", "Locator", "Target",
        "Widget", "Field", "Button", "Text Input", "Resource ID"
    ])
    
    # Map INPUT column with all possible variations
    input_col = find_column(cols, [
        "Input", "Test Data", "Data", "Input/TestData", "TestData",
        "Test Input", "Value", "Input Value", "Inputvalue", "Params", "Input Data"
    ])
    
    # Map EXPECTED_RESULT column with all possible variations
    expected_result_col = find_column(cols, [
        "Expected Result", "Expected", "Result", "Output", "ExpectedResult",
        "Expected Output", "Expectation", "Requirement", "Validation",
        "Assertion", "Verify", "Expected Outcome"
    ])

    # Validate that we have minimum required columns
    if not test_case_id_col:
        logger.warning(f"Could not find Test Case ID column. Available columns: {list(cols)} Defaulting to auto-generated IDs.")
    
    logger.info(f"Mapped columns:")
    logger.info(f"  Test Case ID: {test_case_id_col}")
    logger.info(f"  Step: {step_col if step_col else 'NOT FOUND'}")
    logger.info(f"  Action: {action_col if action_col else 'NOT FOUND'}")
    logger.info(f"  Element: {element_col if element_col else 'NOT FOUND'}")
    logger.info(f"  Input: {input_col if input_col else 'NOT FOUND'}")
    logger.info(f"  Expected Result: {expected_result_col if expected_result_col else 'NOT FOUND'}")

    test_steps = []
    for idx, (_, row) in enumerate(df.iterrows(), 1):
        try:
            # Extract values with safe handling of missing columns
            test_id = str(row[test_case_id_col]).strip() if test_case_id_col else f"TEST_{idx}"
            
            step_num = str(row[step_col]).strip() if step_col and pd.notna(row[step_col]) else str(idx)
            action = str(row[action_col]).strip() if action_col and pd.notna(row[action_col]) else "Unknown"
            element = str(row[element_col]).strip() if element_col and pd.notna(row[element_col]) else "Unknown"
            input_data = str(row[input_col]).strip() if input_col and pd.notna(row[input_col]) else ""
            expected = str(row[expected_result_col]).strip() if expected_result_col and pd.notna(row[expected_result_col]) else "Success"
            
            test_steps.append({
                "test_case_id": test_id,
                "step": step_num,
                "action": action,
                "element": element,
                "input": input_data,
                "expected_result": expected
            })
            logger.debug(f"Loaded step {idx}: TestID={test_id}, Step={step_num}, Action={action}")
        except Exception as e:
            logger.warning(f"Error processing row {idx}: {e}")
            continue
    
    logger.info(f"Successfully loaded {len(test_steps)} test steps")
    return test_steps