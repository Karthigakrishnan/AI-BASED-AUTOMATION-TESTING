"""
Enhanced Input Handler for Text Fields
Handles problematic input scenarios with multiple fallback strategies
"""

from appium.webdriver.common.appiumby import AppiumBy
import time


class EnhancedInputHandler:
    """Handle text input with multiple strategies"""
    
    def __init__(self, driver):
        self.driver = driver
    
    def input_text(self, element, text, verify=True):
        """
        Input text with verification and multiple strategies
        
        Args:
            element: WebElement to input text into
            text: Text to input
            verify: Whether to verify text was entered
        
        Returns:
            tuple: (success: bool, message: str)
        """
        text = str(text)
        print(f"    📝 Attempting to input: '{text}'")
        
        # Strategy 1: Standard approach
        success, message = self._strategy_standard(element, text)
        if success and self._verify_input(element, text):
            return True, f"Input successful (standard): {text}"
        
        print(f"    ⚠️ Standard input failed, trying character-by-character...")
        
        # Strategy 2: Character by character
        success, message = self._strategy_char_by_char(element, text)
        if success and self._verify_input(element, text):
            return True, f"Input successful (char-by-char): {text}"
        
        print(f"    ⚠️ Char-by-char failed, trying with Actions...")
        
        # Strategy 3: Using Actions API
        success, message = self._strategy_actions(element, text)
        if success and self._verify_input(element, text):
            return True, f"Input successful (actions): {text}"
        
        print(f"    ⚠️ Actions failed, trying ADB input...")
        
        # Strategy 4: ADB direct input (Android only)
        success, message = self._strategy_adb(element, text)
        if success and self._verify_input(element, text):
            return True, f"Input successful (ADB): {text}"
        
        # All strategies failed
        actual = element.text or element.get_attribute('text') or ''
        return False, f"All input strategies failed. Expected: '{text}', Found: '{actual}'"
    
    def _strategy_standard(self, element, text):
        """Strategy 1: Standard Appium input"""
        try:
            # Click to focus
            element.click()
            time.sleep(0.3)
            
            # Clear field
            element.clear()
            time.sleep(0.2)
            
            # Send text
            element.send_keys(text)
            time.sleep(0.5)
            
            # Close keyboard
            self._close_keyboard()
            
            return True, "Standard input completed"
        except Exception as e:
            return False, f"Standard input error: {str(e)}"
    
    def _strategy_char_by_char(self, element, text):
        """Strategy 2: Send text character by character"""
        try:
            # Click and clear
            element.click()
            time.sleep(0.3)
            element.clear()
            time.sleep(0.2)
            
            # Send each character
            for i, char in enumerate(text):
                element.send_keys(char)
                time.sleep(0.08)  # Delay between chars
                
                # Verify character appeared
                if i % 5 == 0:  # Check every 5 characters
                    current = element.text or element.get_attribute('text') or ''
                    if text[:i+1] not in current:
                        print(f"      ⚠️ Character verification failed at position {i}")
            
            time.sleep(0.3)
            self._close_keyboard()
            
            return True, "Char-by-char input completed"
        except Exception as e:
            return False, f"Char-by-char error: {str(e)}"
    
    def _strategy_actions(self, element, text):
        """Strategy 3: Use ActionChains (for complex scenarios)"""
        try:
            from selenium.webdriver.common.action_chains import ActionChains
            
            element.click()
            time.sleep(0.3)
            element.clear()
            time.sleep(0.2)
            
            # Use Actions
            actions = ActionChains(self.driver)
            actions.click(element)
            actions.send_keys(text)
            actions.perform()
            
            time.sleep(0.5)
            self._close_keyboard()
            
            return True, "Actions input completed"
        except Exception as e:
            return False, f"Actions error: {str(e)}"
    
    def _strategy_adb(self, element, text):
        """Strategy 4: Use ADB to input text (Android only)"""
        try:
            import subprocess
            
            # Click to focus field
            element.click()
            time.sleep(0.3)
            
            # Clear using keyevents
            for _ in range(50):  # Clear up to 50 chars
                subprocess.run(['adb', 'shell', 'input', 'keyevent', '67'], 
                             capture_output=True, timeout=1)  # DEL key
            
            time.sleep(0.2)
            
            # Input text via ADB
            # Escape special characters
            escaped_text = text.replace(' ', '%s').replace("'", "\\'")
            subprocess.run(['adb', 'shell', 'input', 'text', escaped_text],
                         capture_output=True, timeout=5)
            
            time.sleep(0.5)
            self._close_keyboard()
            
            return True, "ADB input completed"
        except Exception as e:
            return False, f"ADB error: {str(e)}"
    
    def _verify_input(self, element, expected_text):
        """Verify text was actually entered"""
        try:
            time.sleep(0.3)
            actual = element.text or element.get_attribute('text') or ''
            
            # Check if expected text is in actual text (case-insensitive)
            match = expected_text.lower() in actual.lower()
            
            if not match:
                print(f"    ❌ Verification: Expected '{expected_text}', Found '{actual}'")
            else:
                print(f"    ✅ Verification: Text entered successfully")
            
            return match
        except:
            return False
    
    def _close_keyboard(self):
        """Try multiple ways to close keyboard"""
        try:
            # Method 1: Appium hide keyboard
            self.driver.hide_keyboard()
        except:
            try:
                # Method 2: Press back button
                self.driver.press_keycode(4)
            except:
                try:
                    # Method 3: Tap outside (works sometimes)
                    self.driver.tap([(10, 10)])
                except:
                    pass  # Keyboard might already be hidden


# Usage in universal_automation.py:
# 
# Add this at the top of the class:
# self.input_handler = EnhancedInputHandler(self.driver)
# 
# Then replace the input action with:
# success, message = self.input_handler.input_text(el, input_data)
