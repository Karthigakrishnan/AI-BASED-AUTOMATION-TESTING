from excel_loader import load_testcases
from graph.automation_graph import build_graph
from config import EXCEL_FILE_PATH

def run():
    print("AI Test Automation Agent Starting...")
    
    # Load the automation graph
    app = build_graph()

    # Load test cases from Excel
    try:
        steps = load_testcases(EXCEL_FILE_PATH)
    except Exception as e:
        print(f"Error loading test cases: {e}")
        return

    print(f"Loaded {len(steps)} test steps.")

    for step_data in steps:
        print(f"\nRunning Step: {step_data['test_id']} - {step_data['step']}")

        # Invoke the graph with the step data
        app.invoke({"step_data": step_data})

    print("\nAll test cases processed.")

if __name__ == "__main__":
    run()