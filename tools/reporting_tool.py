import json
import os
from datetime import datetime
from jinja2 import Template
from config import REPORT_OUTPUT_DIR

class ReportingTool:
    def __init__(self):
        self.history = []

    def execute(self, data):
        test_id = data.get("test_id", "")
        step = data.get("step", "")
        action = data.get("action", "")
        element = data.get("element", "")
        result = data.get("result", "fail")
        scenario = data.get("scenario", f"Step {step} - {action} on {element}")
        expected = data.get("expected_result", "N/A")
        actual = data.get("validation_reason", "Action complete")
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        entry = {
            "Test_ID": test_id,
            "Scenario": scenario,
            "Step": step,
            "Expected_Output": expected,
            "Actual_Output": actual,
            "Status": result,
            "Timestamp": timestamp
        }
        self.history.append(entry)

        print(f"[ReportingTool] Recorded: {test_id} | Result: {result}")
        
        # Save incremental JSON for reliability
        self.generate_reports()

        return {
            "tool": "reporting_tool",
            "status": "logged"
        }

    def generate_reports(self):
        # 1. Generate JSON Report
        json_path = os.path.join(REPORT_OUTPUT_DIR, "execution_report.json")
        with open(json_path, "w") as f:
            json.dump(self.history, f, indent=4)

        # 2. Generate HTML Report
        template_path = "report_template.html"
        if os.path.exists(template_path):
            with open(template_path, "r") as f:
                template_str = f.read()
            
            template = Template(template_str)
            html_content = template.render(
                results=self.history,
                total_tests=len(self.history),
                passed=len([r for r in self.history if r["status"] == "pass"]),
                failed=len([r for r in self.history if r["status"] == "fail"]),
                execution_time=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            )
            
            html_path = os.path.join(REPORT_OUTPUT_DIR, "execution_report.html")
            with open(html_path, "w", encoding="utf-8") as f:
                f.write(html_content)