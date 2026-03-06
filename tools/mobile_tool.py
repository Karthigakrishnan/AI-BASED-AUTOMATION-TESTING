import os
from datetime import datetime
from appium import webdriver
from appium.options.common.base import AppiumOptions
from appium.webdriver.common.appiumby import AppiumBy
from config import APPIUM_SERVER, DEVICE_CAPS, REPORT_OUTPUT_DIR

class MobileTool:
    def __init__(self):
        self.driver = None

    def _get_driver(self):
        if self.driver is None:
            try:
                options = AppiumOptions()
                for key, value in DEVICE_CAPS.items():
                    options.set_capability(key, value)
                
                print(f"[MobileTool] Connecting to Appium at {APPIUM_SERVER}...")
                self.driver = webdriver.Remote(APPIUM_SERVER, options=options)
                self.driver.implicitly_wait(10) # wait up to 10 seconds for elements to appear
                print("[MobileTool] Real Appium connection established.")
            except Exception as e:
                print(f"[MobileTool] Connection failed: {e}")
                # Fallback to simulated mode if connection fails for safety
                self.driver = None
        return self.driver

    def _take_screenshot(self, action_name):
        if not self.driver:
            return None
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"screenshot_{action_name}_{timestamp}.png"
        filepath = os.path.join(REPORT_OUTPUT_DIR, filename)
        
        try:
            self.driver.save_screenshot(filepath)
            return filepath
        except Exception as e:
            print(f"[MobileTool] Screenshot failed: {e}")
            return None

    def get_page_source(self):
        import time
        driver = self._get_driver()
        if not driver:
            return "<root><simulated_view/></root>"
        try:
            time.sleep(2) # Give the UI a moment to settle after navigation/launch
            return driver.page_source
        except Exception as e:
            print(f"[MobileTool] Failed to get page source: {e}")
            return ""

    def execute(self, data):
        action = data.get("action")
        target = data.get("target", "element")
        value = data.get("data", "")
        
        driver = self._get_driver()

        print(f"[MobileTool] Action: {action}, Target: {target}, Value: {value}")
        
        screenshot_path = self._take_screenshot(action)
        
        if not driver:
            print("[MobileTool] WARNING: Running in SIMULATED mode. No real device actions will be taken.")
            return {
                "tool": "mobile_tool", 
                "status": "success (SIMULATED)", 
                "action_performed": action,
                "screenshot": screenshot_path,
                "note": "Connect Appium server and a real device to perform actual actions."
            }

        try:
            if action in ["launch", "open"]:
                package = DEVICE_CAPS.get("appPackage")
                if package:
                    print(f"[MobileTool] Launching app: {package}")
                    driver.activate_app(package)
                else:
                    print("[MobileTool] No appPackage found in config for launch.")
                return {
                    "tool": "mobile_tool",
                    "status": "pass",
                    "action_performed": action,
                    "screenshot": screenshot_path,
                    "reason": data.get("reason", "")
                }
                
            if action == "scroll":
                driver.swipe(470, 1400, 470, 400, 400)
                return {
                    "tool": "mobile_tool",
                    "status": "pass",
                    "action_performed": action,
                    "screenshot": screenshot_path,
                    "reason": data.get("reason", "")
                }
            
            # Determine how to find the element
            locator_type = data.get("locator_type")
            
            if locator_type == "resource-id":
                el = driver.find_element(by=AppiumBy.ID, value=target)
            elif locator_type == "accessibility-id":
                el = driver.find_element(by=AppiumBy.ACCESSIBILITY_ID, value=target)
            elif locator_type == "text":
                el = driver.find_element(by=AppiumBy.XPATH, value=f"//*[@text='{target}' or @content-desc='{target}']")
            elif locator_type == "xpath":
                el = driver.find_element(by=AppiumBy.XPATH, value=target)
            else:
                # Default behavior: Try ID then Accessibility ID
                try:
                    el = driver.find_element(by=AppiumBy.ID, value=target)
                except:
                    el = driver.find_element(by=AppiumBy.ACCESSIBILITY_ID, value=target)

            if action in ["tap", "click"]:
                el.click()
            elif action == "input":
                el.send_keys(value)
            elif action == "verify":
                # If we reached here, find_element succeeded
                print(f"[MobileTool] Verified presence of {target}")

            return {
                "tool": "mobile_tool",
                "status": "pass",
                "action_performed": action,
                "screenshot": screenshot_path,
                "reason": data.get("reason", "")
            }
        except Exception as e:
            print(f"[MobileTool] Interaction failed: {e}")
            return {
                "tool": "mobile_tool",
                "status": "fail",
                "error": str(e)
            }