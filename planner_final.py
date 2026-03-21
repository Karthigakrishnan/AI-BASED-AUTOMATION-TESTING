"""
Universal AI Test Automation Planner & Agent Logic
Compatible with excel_loader.py column structure.
Works for any mobile application without hardcoded branding.
"""

import pandas as pd
import json
from datetime import datetime
from typing import Dict, List, Optional
from excel_loader import load_testcases
from config import EXCEL_FILE_PATH, GROQ_API_KEY, MODEL_NAME, AI_PROVIDER, OLLAMA_BASE_URL, ANTHROPIC_API_KEY, SARVAM_API_KEY

class CoursePlanner:
    """
    Universal test planner that works with any Excel test suite structure.
    Used for generating static plans and exported configurations.
    """
    
    def __init__(self, excel_file: str = EXCEL_FILE_PATH):
        """Initialize planner with Excel file"""
        self.excel_file = excel_file
        self.test_steps = []
        self.execution_plan = []
        
        self.load_data()
    
    def load_data(self):
        """Load test steps using robust universal loader"""
        try:
            self.test_steps = load_testcases(self.excel_file)
            print(f"✓ Loaded {len(self.test_steps)} test steps from {self.excel_file}")
        except Exception as e:
            print(f"✗ Error loading Excel file: {e}")
            self.test_steps = []
    
    def generate_execution_plan(self) -> List[Dict]:
        """
        Generate execution plan from loaded steps.
        """
        if not self.test_steps:
            print("✗ No test steps loaded")
            return []
        
        self.execution_plan = []
        for step_data in self.test_steps:
            # Map standard loader keys to planner format
            step_config = {
                'step_number': step_data['step'],
                'action': step_data['action'].lower().strip(),
                'element': step_data['element'],
                'input_data': step_data['input'],
                'expected_result': step_data['expected_result'],
                'description': f"{step_data['action']} on {step_data['element']}",
                'locator': self.get_element_locator(step_data['element']),
                'tool': self._determine_tool(step_data['action'])
            }
            self.execution_plan.append(step_config)
            
        print(f"✓ Generated execution plan with {len(self.execution_plan)} steps")
        return self.execution_plan

    def get_element_locator(self, element_id: str) -> Dict:
        """
        Stub for getting locator details.
        Defaults to 'id' search; dynamic AI will refine this during live execution.
        """
        return {
            'type': 'id',
            'value': element_id,
            'description': f'Element: {element_id}'
        }

    def _determine_tool(self, action: str) -> str:
        """Determine which tool to use based on action"""
        action = action.lower().strip()
        if action in ['tap', 'click', 'input', 'enter', 'type', 'scroll', 'swipe', 'launch', 'open']:
            return 'mobile_tool'
        elif action in ['verify', 'check', 'validate', 'should', 'ensure']:
            return 'validation_tool'
        elif action in ['api_call', 'request', 'post', 'get']:
            return 'api_tool'
        else:
            return 'mobile_tool'

    def export_for_agent(self, output_file: str = "agent_plan.json"):
        """Export plan in format for agent.py"""
        if not self.execution_plan:
            self.generate_execution_plan()
        
        agent_plan = {
            'test_name': 'Universal Test Suite',
            'total_steps': len(self.execution_plan),
            'generated_at': datetime.now().isoformat(),
            'steps': []
        }
        
        for step in self.execution_plan:
            agent_step = {
                'step': step['step_number'],
                'action': step['action'],
                'target': step['element'],
                'data': step['input_data'],
                'tool': step['tool'],
                'locator_type': step['locator']['type'],
                'locator_value': step['locator']['value'],
                'expected': step['expected_result'],
                'description': step['description']
            }
            agent_plan['steps'].append(agent_step)
        
        with open(output_file, 'w') as f:
            json.dump(agent_plan, f, indent=2)
        print(f"✓ Agent plan exported to {output_file}")
        
    def export_for_automation_runner(self, output_file: str = "automation_config.json"):
        """Export plan for automation_runner.py"""
        if not self.execution_plan:
            self.generate_execution_plan()
        
        runner_config = {
            'test_suite': 'Universal Automation',
            'app_config': {
                'platform': 'Android',
                'device': 'Android Device'
            },
            'test_steps': []
        }
        
        for step in self.execution_plan:
            runner_step = {
                'id': step['step_number'],
                'action': step['action'],
                'element': step['element'],
                'input': step['input_data'],
                'locator': {
                    'by': step['locator']['type'],
                    'value': step['locator']['value']
                },
                'validation': {
                    'expected': step['expected_result']
                }
            }
            runner_config['test_steps'].append(runner_step)
        
        with open(output_file, 'w') as f:
            json.dump(runner_config, f, indent=2)
        print(f"✓ Automation config exported to {output_file}")

    def print_execution_summary(self):
        """Print summary of current execution plan"""
        if not self.execution_plan:
            self.generate_execution_plan()

        print("\n" + "="*80)
        print(f"{'Step':<5} | {'Action':<12} | {'Element':<25} | {'Tool':<15}")
        print("="*80)
        for step in self.execution_plan:
            print(f"{str(step['step_number']):<5} | {step['action']:<12} | {step['element']:<25} | {step['tool']:<15}")
        print("="*80 + "\n")

def direct_planner(test_step):
    """
    Direct Planner: Maps test step to tool command using simple rule-based logic.
    Bypasses LLM for faster execution when AI is not requested.
    """
    step_str = str(test_step.get('action', '')).lower().strip()
    element = str(test_step.get('element', '')).strip()
    input_data = str(test_step.get('input', '')).strip()
    
    # Map actions to standard tool commands
    action_map = {
        'tap': 'tap',
        'click': 'tap',
        'input': 'input',
        'type': 'input',
        'enter': 'input',
        'verify': 'verify',
        'check': 'verify',
        'launch': 'launch',
        'open': 'launch',
        'scroll': 'scroll',
        'swipe': 'swipe'
    }
    
    # Determine normalized action
    norm_action = 'tap' # Default
    for key, val in action_map.items():
        if key in step_str:
            norm_action = val
            break
            
    # Determine tool
    tool = 'mobile_tool'
    if norm_action == 'verify':
        tool = 'validation_tool'
        
    return {
        "tool": tool,
        "action": norm_action,
        "target": element,
        "data": input_data,
        "locator_type": None, # Will use MobileTool's internal priority (locators.json fallback)
        "reason": "Direct execution (Rule-based)"
    }

def planner(test_step, ui_xml=None):
    """
    Dynamic Live Planner: Interprets test step using LLM with multi-provider fallback.
    Order: Priority Provider -> Anthropic -> Groq -> Ollama -> Rules
    """
    
    # Clean UI Hierarchy once to save tokens
    ui_hierarchy = ui_xml if ui_xml else ""
    if ui_hierarchy:
        for tag in ["android.widget.", "android.view.", "FrameLayout", "LinearLayout", "RelativeLayout", "ViewGroup"]:
            ui_hierarchy = ui_hierarchy.replace(tag, tag[0] if "." in tag else tag[:2])
    
    # Try Providers in Order
    providers_to_try = []
    
    # 1. Primary provider from config
    providers_to_try.append(AI_PROVIDER)
    
    # 2. Add others as backups
    for p in ["sarvam", "anthropic", "groq", "ollama"]:
        if p not in providers_to_try:
            providers_to_try.append(p)
            
    for provider in providers_to_try:
        try:
            # --- Anthropic Logic ---
            if provider == "anthropic" and ANTHROPIC_API_KEY and ANTHROPIC_API_KEY not in ["your_anthropic_api_key_here", ""]:
                import anthropic
                client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
                
                model = MODEL_NAME if AI_PROVIDER == "anthropic" else "claude-3-5-sonnet-20240620"
                
                prompt = _get_prompt(test_step, ui_hierarchy)
                
                message = client.messages.create(
                    model=model,
                    max_tokens=1024,
                    messages=[{"role": "user", "content": prompt}],
                    system="You are a mobile automation assistant. Always respond with valid JSON.",
                    temperature=0
                )
                
                return _parse_json_res(message.content[0].text)

            # --- OpenAI-Compatible Logic (Sarvam/Groq/Ollama) ---
            elif provider in ["sarvam", "groq", "ollama"]:
                is_ollama = provider == "ollama"
                is_sarvam = provider == "sarvam"
                
                if is_ollama:
                    api_key = "ollama"
                    base_url = OLLAMA_BASE_URL
                elif is_sarvam:
                    api_key = SARVAM_API_KEY
                    base_url = "https://api.sarvam.ai/v1"
                else:
                    api_key = GROQ_API_KEY
                    base_url = "https://api.groq.com/openai/v1"
                
                if not api_key or api_key in ["your_groq_api_key_here", "your_sarvam_api_key_here", ""]:
                    continue
                    
                from openai import OpenAI
                client = OpenAI(api_key=api_key, base_url=base_url, timeout=15.0)
                
                # Model selection
                if AI_PROVIDER == provider:
                    model = MODEL_NAME 
                elif provider == "sarvam":
                    model = "sarvam-1"
                elif provider == "groq":
                    model = "llama-3.3-70b-versatile"
                else:
                    model = "llama3"
                
                prompt = _get_prompt(test_step, ui_hierarchy)
                
                completion = client.chat.completions.create(
                    model=model,
                    messages=[{"role": "user", "content": prompt}],
                    temperature=0,
                    response_format={"type": "json_object"} if not is_ollama else None
                )
                
                return _parse_json_res(completion.choices[0].message.content)

        except Exception as e:
            print(f"[Planner] {provider.capitalize()} Error: {e}. Trying next...")

    # Rule-based Fallback (Improved)
    print("[Planner] All AI providers failed. Falling back to rules.")
    step_str = str(test_step).lower()
    
    # Extract target from step string
    target = "unknown"
    words = step_str.split()
    if len(words) > 1:
        # Simple heuristic: last word if it's not a verb
        last_word = words[-1].strip('".')
        if last_word not in ["tap", "click", "enter", "input", "type"]:
            target = last_word

    if any(k in step_str for k in ["launch", "open"]):
        return {"tool": "mobile_tool", "action": "launch", "target": "app", "reason": "Rule-based fallback"}
    elif any(k in step_str for k in ["tap", "click"]):
        return {"tool": "mobile_tool", "action": "tap", "target": target, "reason": "Rule-based fallback"}
    elif any(k in step_str for k in ["enter", "type", "input"]):
        return {"tool": "mobile_tool", "action": "input", "target": target, "data": _extract_input_data(test_step), "reason": "Rule-based fallback"}
    
    return {"tool": "mobile_tool", "action": "tap", "target": target, "reason": "Rule-based fallback"}

def _get_prompt(test_step, ui_hierarchy):
    if ui_hierarchy:
        return f"""
        You are a universal mobile automation expert. 
        Parse this instruction and find the best UI element from the hierarchy.

        Rules:
        1. Prioritize: content-desc (semantic label) > resource-id > text.
        2. The "target" MUST be the EXACT attribute value from the XML.
        3. Use accessibility-id for content-desc, and resource-id for resource-id.
        4. Use XPath ONLY if nothing else matches.

        Return ONLY a JSON object:
        - tool: (mobile_tool, validation_tool)
        - action: (tap, input, verify, launch, scroll, swipe)
        - target: (exact attribute value from XML)
        - locator_type: (resource-id, text, accessibility-id, xpath)
        - reason: (brief explanation)
        - data: (text to input if action is input)
        
        Test Step: {test_step}
        UI Hierarchy: {ui_hierarchy[:8000]}
        JSON:"""
    else:
        return f"""
        Parse this mobile test step and return a JSON object:
        - tool: (mobile_tool, validation_tool)
        - action: (tap, input, verify, launch)
        - target: (element name or id)
        - data: (text to input if applicable)
        
        Step: "{test_step}"
        JSON:"""

def _parse_json_res(res_text):
    # Simple extractor for JSON if the model adds markdown
    if "```json" in res_text:
        res_text = res_text.split("```json")[1].split("```")[0].strip()
    elif "{" in res_text:
        res_text = res_text[res_text.find("{"):res_text.rfind("}")+1]
        
    res = json.loads(res_text)
    
    # Standardize tool names
    tool_map = {"appium": "mobile_tool", "ui_automator": "mobile_tool", "ui automator": "mobile_tool"}
    if res.get("tool", "").lower() in tool_map:
        res["tool"] = tool_map[res["tool"].lower()]
        
    return res

def _extract_input_data(test_step):
    """Simple heuristic to extract data from 'enter [data] in [target]'"""
    step_str = str(test_step).lower()
    if "enter" in step_str and "in" in step_str:
        try:
            return test_step.split("enter")[1].split("in")[0].strip()
        except: pass
    return "sample_data"

def main():
    """Main execution entry point"""
    print("\n" + "="*80)
    print(" " * 25 + "UNIVERSAL TEST PLANNER")
    print("="*80 + "\n")
    
    planner_inst = CoursePlanner()
    planner_inst.generate_execution_plan()
    planner_inst.print_execution_summary()
    
    print("Generating output files...")
    planner_inst.export_for_agent()
    planner_inst.export_for_automation_runner()
    
    print("\n✓ Planning complete!\n")

if __name__ == "__main__":
    main()
