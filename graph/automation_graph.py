from langgraph.graph import StateGraph
from tools.tool_registry import TOOLS
from planner import planner
from typing import TypedDict, Optional

class AgentState(TypedDict):
    step_data: dict
    plan: Optional[dict]
    result: Optional[dict]
    validation_result: Optional[dict]
    retry_count: int

def planner_node(state: AgentState):
    step_data = state.get("step_data")
    if not step_data:
        return {"plan": {"tool": "validation_tool", "action": "unknown"}}
    
    # Try to get UI Hierarchy for mobile steps
    ui_xml = None
    mobile_tool = TOOLS.get("mobile_tool")
    if mobile_tool:
        print("[Graph] Fetching UI Hierarchy for better planning...")
        ui_xml = mobile_tool.get_page_source()

    plan = planner(step_data["step"], ui_xml=ui_xml)
    return {"plan": plan, "retry_count": 0}

def tool_node(state: AgentState):
    plan = state["plan"]
    print(f"[Graph] Executing Plan: {plan}")
    
    if not isinstance(plan, dict):
        return {"result": {"status": "fail", "error": f"Invalid plan format: {type(plan)}"}}

    tool_name = plan.get("tool")
    if isinstance(tool_name, list):
        tool_name = tool_name[0]
        
    tool = TOOLS.get(tool_name)
    retry_count = state.get("retry_count", 0)
    
    execution_data = {**plan, **state["step_data"]}
    
    try:
        if not tool:
            raise ValueError(f"Tool '{tool_name}' not found in registry.")
            
        result = tool.execute(execution_data)
        return {"result": result, "retry_count": 0} # Reset retry on success
    except Exception as e:
        print(f"[Graph] Exception in tool execution: {e}")
        return {"result": {"status": "fail", "error": str(e)}}

def healing_node(state: AgentState):
    retry_count = state.get("retry_count", 0)
    if retry_count >= 2:
        return {"result": {"status": "fail", "error": "Max retries reached after self-healing attempts."}}
    
    print(f"[Graph] Attempting AI Self-Healing... (Attempt {retry_count + 1})")
    
    step_data = state["step_data"]
    failed_plan = state["plan"]
    error = state["result"].get("error", "Unknown error")
    
    # Ask planner for a DIFFERENT approach
    prompt = f"""
    The previous attempt to perform this step failed.
    Step: "{step_data['step']}"
    Previous Plan: {failed_plan}
    Error: {error}
    
    Provide a NEW alternative plan (different target or action) to achieve the same goal.
    Return ONLY a JSON object.
    """
    
    new_plan = planner(prompt) # Use planner function with healing context
    return {"plan": new_plan, "retry_count": retry_count + 1}

def validation_node(state: AgentState):
    validation_tool = TOOLS.get("validation_tool")
    actual_status = state.get("result", {}).get("status", "unknown")
    
    validation_data = {
        "expected": state["step_data"]["expected"],
        "actual": actual_status
    }
    
    validation_result = validation_tool.execute(validation_data)
    return {"validation_result": validation_result}

def report_node(state: AgentState):
    reporting_tool = TOOLS.get("reporting_tool")
    
    report_data = {
        "test_id": state["step_data"]["test_id"],
        "scenario": state["step_data"].get("scenario", "N/A"),
        "step": state["step_data"]["step"],
        "result": state["validation_result"]["status"],
        "screenshot": state.get("result", {}).get("screenshot")
    }
    
    reporting_tool.execute(report_data)
    return state

def should_continue(state: AgentState):
    result = state.get("result", {})
    if result.get("status") == "fail" and state.get("retry_count", 0) < 2:
        return "heal"
    return "continue"

def build_graph():
    graph = StateGraph(AgentState)

    graph.add_node("planner", planner_node)
    graph.add_node("tool_executor", tool_node)
    graph.add_node("healer", healing_node)
    graph.add_node("validation", validation_node)
    graph.add_node("report", report_node)

    graph.set_entry_point("planner")

    graph.add_edge("planner", "tool_executor")
    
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

    return graph.compile()