from langgraph.graph import StateGraph
from tools.tool_registry import TOOLS
from planner_final import planner, direct_planner
from typing import TypedDict, Optional
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class AgentState(TypedDict):
    step_data: dict
    plan: Optional[dict]
    result: Optional[dict]
    validation_result: Optional[dict]
    retry_count: int

def planner_node(state: AgentState):
    """
    Planning node: Converts test step into execution plan using Groq LLM.
    
    Fetches UI hierarchy XML and uses semantic analysis to create optimal plan.
    """
    step_data = state.get("step_data")
    
    if not step_data:
        logger.error("[Graph] No step_data provided to planner")
        return {"plan": {"tool": "validation_tool", "action": "unknown"}, "retry_count": 0}
    
    logger.info(f"[Graph] Planning step: {step_data.get('test_case_id')} - {step_data.get('step')}")
    
    # Try to get UI Hierarchy for better planning (except for launch actions)
    ui_xml = None
    action = step_data.get('action', '').lower()
    
    if 'launch' not in action:
        mobile_tool = TOOLS.get("mobile_tool")
        if mobile_tool and mobile_tool.driver:  # Only fetch if we have an active driver
            logger.info("[Graph] Fetching UI Hierarchy for element detection...")
            try:
                ui_xml = mobile_tool.get_page_source()
                logger.info("[Graph] UI Hierarchy retrieved successfully")
            except Exception as e:
                logger.warning(f"[Graph] Failed to get UI hierarchy: {e}")
        else:
            logger.info("[Graph] Skipping UI hierarchy (no Appium connection)")

    # Call planner with structured step data
    try:
        plan = planner(step_data, ui_xml=ui_xml)
        logger.info(f"[Graph] Plan created: {plan}")
        return {"plan": plan, "retry_count": 0}
    except Exception as e:
        logger.error(f"[Graph] Planning failed: {e}")
        return {
            "plan": {"tool": "mobile_tool", "action": "unknown", "target": "unknown", "data": ""},
            "retry_count": 0
        }

def direct_execution_node(state: AgentState):
    """
    Direct Execution Node: Converts test step into execution plan WITHOUT AI.
    Follows identifying direct mapping from Excel to tool actions.
    """
    step_data = state.get("step_data")
    if not step_data:
        logger.error("[Graph] No step_data provided to direct_execution")
        return {"plan": {"tool": "validation_tool", "action": "unknown"}, "retry_count": 0}
    
    logger.info(f"[Graph] Direct executing step: {step_data.get('test_case_id')} - {step_data.get('step')}")
    
    try:
        plan = direct_planner(step_data)
        logger.info(f"[Graph] Direct Plan created: {plan}")
        return {"plan": plan, "retry_count": 0}
    except Exception as e:
        logger.error(f"[Graph] Direct Planning failed: {e}")
        return {
            "plan": {"tool": "mobile_tool", "action": "unknown", "target": "unknown", "data": ""},
            "retry_count": 0
        }

def tool_node(state: AgentState):
    """
    Execution node: Executes the planned action using the appropriate tool.
    """
    plan = state["plan"]
    step_data = state["step_data"]
    
    logger.info(f"[Graph] ====== EXECUTING PLAN ======")
    logger.info(f"[Graph] Plan: {plan}")
    
    if not isinstance(plan, dict):
        error_msg = f"Invalid plan format: {type(plan)}"
        logger.error(f"[Graph] {error_msg}")
        return {
            "result": {"status": "fail", "error": error_msg},
            "retry_count": 0
        }

    tool_name = plan.get("tool")
    if isinstance(tool_name, list):
        tool_name = tool_name[0]
        
    tool = TOOLS.get(tool_name)
    
    if not tool:
        error_msg = f"Tool '{tool_name}' not found in registry"
        logger.error(f"[Graph] {error_msg}")
        return {
            "result": {"status": "fail", "error": error_msg},
            "retry_count": 0
        }
    
    # Keep plan's structured fields (action, target, data from LLM)
    # Don't let step_data raw fields override them
    execution_data = {
        "tool": plan.get("tool"),
        "action": plan.get("action"),  # From LLM planning (normalized)
        "target": plan.get("target"),  # From LLM planning (normalized)
        "data": plan.get("data"),  # From LLM planning (normalized)
        "locator_type": plan.get("locator_type"),  # From LLM (resource-id, text, etc.)
        "step_data": step_data,  # Keep full step data as context
        "test_case_id": step_data.get("test_case_id"),
        "step": step_data.get("step"),
        "expected_result": step_data.get("expected_result")
    }
    
    try:
        logger.info(f"[Graph] Executing tool: {tool_name}")
        result = tool.execute(execution_data)
        
        success_statuses = ["success", "pass", "success (SIMULATED)", "PASS"]
        if result.get("status") in success_statuses:
            logger.info(f"[Graph] Execution successful: {result.get('status')}")
            return {"result": result, "retry_count": 0}
        else:
            logger.warning(f"[Graph] Execution failed: {result.get('error', 'Unknown error')}")
            return {"result": result, "retry_count": state.get("retry_count", 0)}
            
    except Exception as e:
        error_msg = str(e)
        logger.error(f"[Graph] Exception in tool execution: {error_msg}")
        return {
            "result": {"status": "fail", "error": error_msg, "tool": tool_name},
            "retry_count": state.get("retry_count", 0)
        }

def healing_node(state: AgentState):
    """
    Self-healing node: Attempts alternative plan when execution fails.
    
    Max 2 retry attempts using different strategies.
    """
    retry_count = state.get("retry_count", 0)
    
    if retry_count >= 2:
        logger.warning("[Graph] Max retries reached - proceeding to validation")
        return {"retry_count": retry_count}
    
    logger.info(f"[Graph] Attempting AI Self-Healing... (Attempt {retry_count + 1}/2)")
    
    step_data = state["step_data"]
    failed_plan = state["plan"]
    error = state["result"].get("error", "Unknown error")
    
    # Build healing context
    healing_prompt = {
        "step": f"HEALING ATTEMPT {retry_count + 1}: Alternative plan needed for: {step_data.get('step')}",
        "action": step_data.get("action", ""),
        "element": step_data.get("element", ""),
        "input": step_data.get("input", ""),
        "expected_result": step_data.get("expected_result", ""),
        "previous_error": error,
        "previous_target": failed_plan.get("target", "")
    }
    
    try:
        # Get fresh UI state
        mobile_tool = TOOLS.get("mobile_tool")
        ui_xml = None
        if mobile_tool:
            try:
                ui_xml = mobile_tool.get_page_source()
            except Exception as e:
                logger.warning(f"[Graph] Failed to get UI for healing: {e}")
        
        # Generate alternative plan
        new_plan = planner(healing_prompt, ui_xml=ui_xml)
        logger.info(f"[Graph] Healing plan generated: {new_plan}")
        return {"plan": new_plan, "retry_count": retry_count + 1}
    except Exception as e:
        logger.error(f"[Graph] Healing plan generation failed: {e}")
        return {"plan": failed_plan, "retry_count": retry_count + 1}

def validation_node(state: AgentState):
    """
    Validation node: Verifies execution result against expected outcome.
    """
    validation_tool = TOOLS.get("validation_tool")
    step_data = state["step_data"]
    result = state.get("result", {})
    
    logger.info("[Graph] ====== VALIDATION ======")
    
    # Build validation data
    validation_data = {
        "expected": step_data.get("expected_result", ""),
        "actual": result.get("status", "unknown"),
        "action": step_data.get("action", ""),
        "target": step_data.get("element", ""),
        "action_status": result  # Pass full action result for element verification
    }
    
    try:
        logger.info(f"[Graph] Validating: Expected={validation_data['expected']}")
        validation_result = validation_tool.execute(validation_data)
        logger.info(f"[Graph] Validation result: {validation_result['status']}")
        return {"validation_result": validation_result}
    except Exception as e:
        logger.error(f"[Graph] Validation failed: {e}")
        return {
            "validation_result": {
                "tool": "validation_tool",
                "status": "fail",
                "message": "Validation error",
                "reason": str(e)
            }
        }

def report_node(state: AgentState):
    """
    Reporting node: Logs execution results to report.
    """
    reporting_tool = TOOLS.get("reporting_tool")
    step_data = state["step_data"]
    validation_result = state.get("validation_result", {})
    result = state.get("result", {})
    
    logger.info("[Graph] ====== REPORTING ======")
    
    report_data = {
        "test_id": step_data.get("test_case_id", ""),
        "step": step_data.get("step", ""),
        "action": step_data.get("action", ""),
        "element": step_data.get("element", ""),
        "expected_result": step_data.get("expected_result", ""),
        "result": validation_result.get("status", "fail"),  # Use validation status as result
        "validation_reason": validation_result.get("reason", "")
    }
    
    try:
        reporting_tool.execute(report_data)
        logger.info("[Graph] Report logged successfully")
    except Exception as e:
        logger.warning(f"[Graph] Reporting failed: {e}")
    
    return state

def should_continue(state: AgentState):
    """
    Conditional logic: Determine next node based on execution result.
    Modified: Bypassing AI healing completely for pure rule-based execution.
    """
    result = state.get("result", {})
    status = result.get("status", "").lower()
    
    if status in ["fail", "error", "failed"]:
        logger.info("[Graph] Execution failed - Self-healing is DISABLED (Rule-based only)")
    
    logger.info("[Graph] Proceeding to validation")
    return "continue"

def build_graph():
    """Build the automation execution graph."""
    logger.info("[Graph] Building automation graph...")
    
    graph = StateGraph(AgentState)

    # Add nodes
    graph.add_node("direct_parser", direct_execution_node)
    graph.add_node("ai_planner", planner_node)
    graph.add_node("tool_executor", tool_node)
    graph.add_node("healer", healing_node)
    graph.add_node("validation", validation_node)
    graph.add_node("report", report_node)

    # Set entry point to direct parser (bypassing AI by default)
    graph.set_entry_point("direct_parser")

    # Define edges
    graph.add_edge("direct_parser", "tool_executor")
    graph.add_edge("ai_planner", "tool_executor")
    
    # Conditional edge for self-healing
    graph.add_conditional_edges(
        "tool_executor",
        should_continue,
        {
            "heal": "healer",
            "continue": "validation"
        }
    )
    
    graph.add_edge("healer", "tool_executor")
    
    graph.add_edge("validation", "report")
    graph.add_edge("report", "__end__")

    compiled_graph = graph.compile()
    logger.info("[Graph] Automation graph built successfully")
    return compiled_graph