from excel_loader import load_testcases
from graph.automation_graph import build_graph
from config import EXCEL_FILE_PATH
import logging
from collections import defaultdict

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def format_execution_log(test_case_id, step_num, action, element, input_data, expected_result, status, reason=""):
    """
    Format structured execution log output.
    """
    log_entry = f"""
{'='*70}
TestCaseID: {test_case_id}
Step: {step_num}
Action: {action}
Element: {element}
Input: {input_data if input_data else 'N/A'}
Expected: {expected_result}
Execution Result: {status}
Reason: {reason}
{'='*70}
"""
    return log_entry

def run():
    """
    Main execution function for AI Test Automation Agent.
    
    Process:
    1. Load Excel test cases with intelligent column mapping
    2. Group steps by test_case_id
    3. Execute steps sequentially
    4. Log results with structured format
    5. Continue execution even if steps fail
    """
    print("\n" + "="*70)
    print("AI TEST AUTOMATION AGENT STARTING...")
    print("="*70)
    
    # Load the automation graph
    try:
        app = build_graph()
        logger.info("Automation graph built successfully")
    except Exception as e:
        logger.error(f"Failed to build automation graph: {e}")
        return

    # Load test cases from Excel
    try:
        steps = load_testcases(EXCEL_FILE_PATH)
    except Exception as e:
        print(f"\n[ERROR] Error loading test cases: {e}")
        logger.error(f"Failed to load test cases: {e}")
        return

    if not steps:
        print("\n[WARNING] No test steps found in Excel file.")
        logger.warning("No test steps found")
        return

    print(f"\n[OK] Loaded {len(steps)} test steps from {EXCEL_FILE_PATH}")
    logger.info(f"Loaded {len(steps)} test steps")

    # Group steps by test_case_id for sequential execution
    test_cases = defaultdict(list)
    for step in steps:
        test_cases[step['test_case_id']].append(step)
    
    print(f"[OK] Organized into {len(test_cases)} test case(s)")
    logger.info(f"Organized into {len(test_cases)} test case(s)")

    # Execution statistics
    total_steps = len(steps)
    passed_steps = 0
    failed_steps = 0
    execution_logs = []

    # Process each test case
    for test_id, test_steps in test_cases.items():
        print(f"\n{'-'*70}")
        print(f"TEST CASE: {test_id}")
        print(f"{'-'*70}")
        logger.info(f"Processing test case: {test_id}")

        # Sort steps by step number (handle numeric, floats like 1.1, and strings)
        def sort_key(s):
            val = str(s.get('step', '0')).strip()
            try:
                return float(val)
            except ValueError:
                return val # Fallback to string sort

        sorted_steps = sorted(test_steps, key=sort_key)

        # Execute steps sequentially
        for step_data in sorted_steps:
            test_case_id = step_data['test_case_id']
            step_num = step_data['step']
            action = step_data['action']
            element = step_data['element']
            input_data = step_data['input']
            expected_result = step_data['expected_result']

            print(f"\n[Step {step_num}] {action} - {element}")
            logger.info(f"Executing step {step_num}: {action} on {element}")

            try:
                # Invoke the graph with the step data for execution
                result = app.invoke({"step_data": step_data})
                
                # Extract execution result from graph output
                graph_result = result.get("result", {})
                execution_status = graph_result.get("status", "unknown")
                execution_failed = graph_result.get("error", "")
                
                # Determine PASS/FAIL based on validation result or raw execution
                if result.get("validation_result"):
                    validation_status = result["validation_result"].get("status", "unknown")
                    if validation_status in ["pass", "PASS"]:
                        status = "PASS"
                        reason = f"Step executed successfully. Validation: {validation_status}"
                        passed_steps += 1
                        print(f"[OK] PASS - {reason}")
                    else:
                        status = "FAIL"
                        val_reason = result["validation_result"].get("reason", "Unknown validation error")
                        reason = f"Validation failed. Expected: {expected_result}, Reason: {val_reason}"
                        failed_steps += 1
                        print(f"[FAIL] FAIL - {reason}")
                else:
                    # Logic for PASS/FAIL from MobileTool
                    if execution_status in ["success", "pass", "success (SIMULATED)", "PASS"]:
                        status = "PASS"
                        reason = "Step executed successfully"
                        passed_steps += 1
                        print(f"[OK] PASS - {reason}")
                    else:
                        status = "FAIL"
                        reason = f"Execution failed: {execution_failed}" if execution_failed else "Unknown error"
                        failed_steps += 1
                        print(f"[FAIL] FAIL - {reason}")
                        logger.warning(f"Step {step_num} failed: {reason}")
                
            except Exception as e:
                status = "FAIL"
                reason = f"Exception during step execution: {str(e)}"
                failed_steps += 1
                print(f"[FAIL] FAIL - {reason}")
                logger.error(f"Step {step_num} exception: {e}")

            # Format and store structured log
            log_entry = format_execution_log(
                test_case_id, step_num, action, element, input_data, expected_result, status, reason
            )
            execution_logs.append(log_entry)
            print(log_entry)

    # Print execution summary
    print(f"\n{'='*70}")
    print("EXECUTION SUMMARY")
    print(f"{'='*70}")
    print(f"Total Steps: {total_steps}")
    print(f"Passed: {passed_steps} [OK]")
    print(f"Failed: {failed_steps} [FAIL]")
    success_rate = (passed_steps / total_steps * 100) if total_steps > 0 else 0
    print(f"Success Rate: {success_rate:.1f}%")
    print(f"{'='*70}\n")

    logger.info(f"Execution complete - Passed: {passed_steps}, Failed: {failed_steps}")
    logger.info(f"Success rate: {success_rate:.1f}%")

if __name__ == "__main__":
    run()