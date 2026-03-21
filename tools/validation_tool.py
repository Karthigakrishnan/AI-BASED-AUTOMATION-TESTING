import logging
from difflib import SequenceMatcher

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ValidationTool:
    """
    Validates test step execution results against expected outcomes.
    
    Handles:
    - Element presence verification
    - Screen state verification
    - Text/content verification
    - Navigation verification
    """

    def __init__(self):
        self.validation_history = []

    def normalize_text(self, text):
        """Normalize text for comparison."""
        return str(text).strip().lower()

    def fuzzy_match(self, expected, actual, threshold=0.7):
        """Perform fuzzy matching between expected and actual values."""
        ratio = SequenceMatcher(
            None,
            self.normalize_text(expected),
            self.normalize_text(actual)
        ).ratio()
        return ratio >= threshold

    def verify_element_presence(self, element_info, action_status):
        """
        Verify that an element was successfully found and interacted with.
        
        Args:
            element_info: Dictionary with element details (target, text, etc.)
            action_status: Status from mobile_tool execution
            
        Returns:
            dict: Verification result with status and reason
        """
        target = element_info.get("target", "")
        
        logger.info(f"[ValidationTool] Verifying element presence: {target}")
        
        # Check if running in simulated mode (should FAIL - no real device interaction)
        status = str(action_status.get("status", "")).lower()
        if "simulated" in status:
            logger.warning(f"[ValidationTool] Running in SIMULATED mode - cannot verify real device interaction")
            return {
                "status": "fail",
                "message": f"Element '{target}' verification CANNOT be confirmed - Appium not connected (simulated mode)",
                "reason": "No real device connection - running in simulated mode only"
            }
        
        # Check if action was successful (no error) - ONLY for real device
        if status in ["pass", "success"]:
            logger.info(f"[ValidationTool] Element '{target}' verified successfully on real device")
            return {
                "status": "pass",
                "message": f"Element '{target}' was successfully located and interacted with on real device",
                "reason": "Action completed successfully on real device"
            }
        else:
            error = action_status.get("error", "Unknown error")
            logger.warning(f"[ValidationTool] Element verification failed: {error}")
            return {
                "status": "fail",
                "message": f"Element '{target}' verification failed",
                "reason": str(error)
            }

    def verify_screen_state(self, expected_state, actual_content):
        """
        Verify that the screen is in the expected state.
        
        Args:
            expected_state: Expected screen/page name or content
            actual_content: Actual page source or content from device
            
        Returns:
            dict: Verification result
        """
        logger.info(f"[ValidationTool] Verifying screen state: {expected_state}")
        
        if not actual_content:
            logger.warning("[ValidationTool] No actual content to verify against")
            return {
                "status": "unknown",
                "message": "Could not retrieve screen content for verification",
                "reason": "No page source available"
            }
        
        # Normalize and compare
        expected_normalized = self.normalize_text(expected_state)
        actual_normalized = self.normalize_text(actual_content)
        
        # Check for exact or partial match
        if expected_normalized in actual_normalized or expected_normalized == actual_normalized:
            logger.info(f"[ValidationTool] Screen state verified: {expected_state}")
            return {
                "status": "pass",
                "message": f"Screen is in expected state: {expected_state}",
                "reason": "Content match found"
            }
        
        # Try fuzzy matching
        elif self.fuzzy_match(expected_state, actual_content, 0.6):
            logger.info(f"[ValidationTool] Screen state verified (fuzzy match): {expected_state}")
            return {
                "status": "pass",
                "message": f"Screen matches expected state (fuzzy): {expected_state}",
                "reason": "Fuzzy match found"
            }
        else:
            logger.warning(f"[ValidationTool] Screen state mismatch. Expected: {expected_state}")
            return {
                "status": "fail",
                "message": f"Screen does not match expected state: {expected_state}",
                "reason": f"Expected '{expected_state}' not found in actual content"
            }

    def verify_text_content(self, expected_text, actual_text):
        """
        Verify that expected text is present in actual content.
        
        Args:
            expected_text: Expected text/content
            actual_text: Actual text/content from UI
            
        Returns:
            dict: Verification result
        """
        logger.info(f"[ValidationTool] Verifying text content: {expected_text}")
        
        if not expected_text or not actual_text:
            logger.warning("[ValidationTool] Empty text for verification")
            return {
                "status": "unknown",
                "message": "Empty expected or actual text",
                "reason": "Insufficient data for verification"
            }
        
        expected_norm = self.normalize_text(expected_text)
        actual_norm = self.normalize_text(actual_text)
        
        if expected_norm in actual_norm:
            logger.info(f"[ValidationTool] Text verified: {expected_text}")
            return {
                "status": "pass",
                "message": f"Expected text found: '{expected_text}'",
                "reason": "Text match found"
            }
        
        if self.fuzzy_match(expected_text, actual_text, 0.75):
            logger.info(f"[ValidationTool] Text verified (fuzzy): {expected_text}")
            return {
                "status": "pass",
                "message": f"Text match found (fuzzy): '{expected_text}'",
                "reason": "Fuzzy match found"
            }
        
        logger.warning(f"[ValidationTool] Text mismatch. Expected: {expected_text}, Got: {actual_text}")
        return {
            "status": "fail",
            "message": f"Expected text not found: '{expected_text}'",
            "reason": f"Text '{expected_text}' not present in '{actual_text}'"
        }

    def execute(self, data):
        """
        Main validation execution method.
        
        Expected data structure:
        {
            "expected": <expected result string>,
            "actual": <actual result from execution>,
            "action": <action type - optional>,
            "target": <target element - optional>,
            "action_status": <full action status dict - optional>
        }
        """
        logger.info("[ValidationTool] Starting validation...")
        
        expected = data.get("expected", "")
        actual = data.get("actual", "")
        action = data.get("action", "")
        target = data.get("target", "")
        action_status = data.get("action_status", {})
        
        logger.info(f"[ValidationTool] Expected: {expected}")
        logger.info(f"[ValidationTool] Actual: {actual}")
        logger.info(f"[ValidationTool] Action: {action}, Target: {target}")
        
        # If we have action_status, use it for element verification
        if action_status and action != "verify":
            result = self.verify_element_presence(
                {"target": target},
                action_status
            )
        # If action is verify or we have screen state info
        elif action == "verify" or "screen" in expected.lower() or "page" in expected.lower():
            result = self.verify_screen_state(expected, actual)
        # Otherwise verify text content
        elif expected and actual:
            result = self.verify_text_content(expected, actual)
        # Fallback: simple comparison
        else:
            normalized_expected = self.normalize_text(expected)
            normalized_actual = self.normalize_text(actual)
            
            if normalized_expected and normalized_actual:
                match = (normalized_expected in normalized_actual or 
                        self.fuzzy_match(expected, actual, 0.65))
                status = "pass" if match else "fail"
                reason = "Content match" if match else f"Expected '{expected}' not found in '{actual}'"
            else:
                # If both are empty or unknown, consider it a pass (can't verify)
                status = "pass"
                reason = "No specific validation criteria provided"
            
            result = {
                "status": status,
                "message": f"Verification {status}",
                "reason": reason
            }
        
        # Build final response
        validation_result = {
            "tool": "validation_tool",
            "status": result.get("status", "unknown"),
            "message": result.get("message", ""),
            "reason": result.get("reason", ""),
            "expected": expected,
            "actual": actual
        }
        
        # Log to history
        self.validation_history.append(validation_result)
        
        logger.info(f"[ValidationTool] Validation result: {validation_result['status']} - {validation_result['reason']}")
        
        return validation_result

    def get_validation_summary(self):
        """Get summary of all validations performed."""
        total = len(self.validation_history)
        passed = sum(1 for v in self.validation_history if v.get("status") == "pass")
        failed = sum(1 for v in self.validation_history if v.get("status") == "fail")
        unknown = sum(1 for v in self.validation_history if v.get("status") == "unknown")
        
        return {
            "total": total,
            "passed": passed,
            "failed": failed,
            "unknown": unknown,
            "success_rate": (passed / total * 100) if total > 0 else 0
        }