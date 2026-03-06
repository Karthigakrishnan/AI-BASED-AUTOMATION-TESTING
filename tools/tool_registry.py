from tools.mobile_tool import MobileTool
from tools.api_tool import APITool
from tools.validation_tool import ValidationTool
from tools.reporting_tool import ReportingTool


TOOLS = {
    "mobile_tool": MobileTool(),
    "api_tool": APITool(),
    "validation_tool": ValidationTool(),
    "reporting_tool": ReportingTool()
}