import json
import os
from config import GROQ_API_KEY, MODEL_NAME

def planner(test_step, ui_xml=None):
    """
    Interprets test step using Groq LLM with advanced UI element identification.
    """
    
    if GROQ_API_KEY and GROQ_API_KEY != "your_groq_api_key_here":
        try:
            from groq import Groq
            client = Groq(api_key=GROQ_API_KEY, timeout=15.0) # Add strict timeout
            
            # Compress UI Hierarchy to save tokens and speed up AI response
            if ui_xml:
                ui_xml = ui_xml.replace("android.widget.", "")
                ui_xml = ui_xml.replace("android.view.", "")
                ui_xml = ui_xml.replace("FrameLayout", "FL")
                ui_xml = ui_xml.replace("LinearLayout", "LL")
                ui_xml = ui_xml.replace("RelativeLayout", "RL")
                ui_xml = ui_xml.replace("ViewGroup", "VG")
                
                prompt = f"""
                You are an expert mobile test automation assistant.
                Your job is to identify which UI element corresponds to a test step.

                Goal: Find the UI element that best matches the instruction.

                Rules:
                - Prefer resource-id if available
                - Otherwise use accessibility-id
                - Otherwise use text attribute
                - Use XPath only if necessary
                - If the exact text is not present, select the closest semantic match (Continue ≈ Next, Login ≈ Sign In)

                Return ONLY a JSON object with:
                - tool: (mobile_tool, validation_tool)
                - action: (tap, input, verify)
                - target: (the identified locator value)
                - locator_type: (resource-id, accessibility-id, text, xpath)
                - reason: (why you chose this element)
                - data: (if the step involves typing, include the text here)

                Test Step: {test_step}
                UI Hierarchy: {ui_xml[:10000]} # Truncate for safety
                JSON:"""
            else:
                prompt = f"""
                Analyze the following mobile test step and return ONLY a JSON object with:
                - tool: (mobile_tool, validation_tool)
                - action: (tap, input, verify)
                - target: (element name or id)
                - data: (text to input if action is input)
                
                Step: "{test_step}"
                JSON:"""
            
            completion = client.chat.completions.create(
                model=MODEL_NAME,
                messages=[{"role": "user", "content": prompt}],
                temperature=0,
                response_format={"type": "json_object"}
            )
            
            raw_content = completion.choices[0].message.content
            print(f"[Planner] Raw Response: {raw_content}")
            res = json.loads(raw_content)
            
            # If AI returned a list, take first element
            if isinstance(res, list):
                res = res[0]
            
            # Ensure critical keys are strings (prevent unhashable list error)
            for key in ["tool", "action", "target"]:
                if key in res and isinstance(res[key], list):
                    res[key] = str(res[key][0]) if res[key] else "unknown"
            
            return res
        except Exception as e:
            print(f"[Planner] Groq API error: {e}. Falling back to rule-based.")

    # Rule-based Fallback
    step_lower = test_step.lower()
    
    if any(k in step_lower for k in ["tap", "click", "touch"]):
        target = step_lower.split("on")[-1].strip() if "on" in step_lower else "button"
        if "click" in step_lower: target = step_lower.split("click")[-1].strip()
        return {"tool": "mobile_tool", "action": "tap", "target": target}
    
    elif any(k in step_lower for k in ["enter", "type", "input"]):
        target = "input_field"
        return {"tool": "mobile_tool", "action": "input", "target": target}
        
    elif any(k in step_lower for k in ["verify", "check", "should"]):
        return {"tool": "validation_tool", "action": "verify", "target": test_step}
        
    elif "api" in step_lower:
        return {"tool": "api_tool", "action": "get", "target": "https://jsonplaceholder.typicode.com/posts/1"}

    return {"tool": "mobile_tool", "action": "tap", "target": "unknown"}