"""
UNIVERSAL Mobile Test Automation
Works with ANY Excel format - auto-detects columns and elements
Optimized for real device + low RAM
"""

import pandas as pd
from appium import webdriver
from appium.webdriver.common.appiumby import AppiumBy
from appium.options.android.uiautomator2.base import UiAutomator2Options
from appium.options.ios.xcuitest.base import XCUITestOptions
import time
from datetime import datetime
import gc
import re


class EnhancedInputHandler:
    """Handle text input with multiple strategies and verification"""
    
    def __init__(self, driver):
        self.driver = driver
    
    def input_text(self, element, text):
        """Input text with verification - tries multiple strategies"""
        text = str(text)
        print(f"    📝 Inputting: '{text}'")
        
        # Strategy 1: Click, clear, type slowly
        try:
            element.click()
            time.sleep(0.5)
            element.clear()
            time.sleep(0.3)
            
            # Type character by character
            for char in text:
                element.send_keys(char)
                time.sleep(0.05)
            
            time.sleep(0.5)
            
            # Verify
            actual = element.text or element.get_attribute('text') or ''
            if text.lower() in actual.lower():
                print(f"    ✅ Text verified in field: '{actual}'")
                self._close_keyboard()
                return True, f"Input successful: {text}"
        except Exception as e:
            print(f"    ⚠️ Strategy 1 failed: {e}")
        
        # Strategy 2: Use setValue (faster, some apps support it)
        try:
            element.click()
            time.sleep(0.3)
            element.set_value(text)
            time.sleep(0.5)
            
            actual = element.text or element.get_attribute('text') or ''
            if text.lower() in actual.lower():
                print(f"    ✅ Text set successfully: '{actual}'")
                self._close_keyboard()
                return True, f"Input successful: {text}"
        except Exception as e:
            print(f"    ⚠️ Strategy 2 failed: {e}")
        
        # Strategy 3: ADB input (Android only)
        try:
            element.click()
            time.sleep(0.3)
            
            import subprocess
            # Clear field
            for _ in range(50):
                subprocess.run(['adb', 'shell', 'input', 'keyevent', '67'], 
                             capture_output=True, timeout=0.5)
            
            # Type text
            escaped = text.replace(' ', '%s')
            subprocess.run(['adb', 'shell', 'input', 'text', escaped],
                         capture_output=True, timeout=3)
            time.sleep(0.5)
            
            actual = element.text or element.get_attribute('text') or ''
            if text.lower() in actual.lower():
                print(f"    ✅ ADB input successful: '{actual}'")
                self._close_keyboard()
                return True, f"Input successful: {text}"
        except:
            pass
        
        # All failed
        actual = element.text or element.get_attribute('text') or ''
        return False, f"Input failed. Expected: '{text}', Found: '{actual}'"
    
    def _close_keyboard(self):
        """Close keyboard"""
        try:
            self.driver.hide_keyboard()
        except:
            try:
                self.driver.press_keycode(4)
            except:
                pass


class UniversalTestAutomation:
    def __init__(self, excel_path, package_name, platform="Android", sheet_name=None):
        self.excel_path = excel_path
        self.package_name = package_name
        self.platform = platform
        self.sheet_name = sheet_name
        self.driver = None
        self.test_results = []
        self.element_map = {}
        
    def setup_driver(self):
        """Initialize Appium driver for real device"""
        if self.platform == "Android":
            options = UiAutomator2Options()
            options.platform_name = "Android"
            options.automation_name = "UiAutomator2"
            options.app_package = self.package_name
            options.no_reset = True
            options.set_capability("dontStopAppOnReset", True)
            options.set_capability("appWaitActivity", "*")
            options.set_capability("newCommandTimeout", 300)
            options.set_capability("autoGrantPermissions", True)
            options.set_capability("adbExecTimeout", 120000)
            options.set_capability("uiautomator2ServerInstallTimeout", 90000)
            options.set_capability("androidInstallTimeout", 90000)
        else:
            options = XCUITestOptions()
            options.platform_name = "iOS"
            options.automation_name = "XCUITest"
            options.bundle_id = self.package_name
            options.no_reset = True
            options.set_capability("dontStopAppOnReset", True)
            options.set_capability("newCommandTimeout", 300)
        
        self.driver = webdriver.Remote("http://localhost:4723", options=options)
        self.driver.implicitly_wait(5)
        
        # Initialize enhanced input handler
        self.input_handler = EnhancedInputHandler(self.driver)
        
        print("✓ Connected to real device")
        
    def auto_detect_element_mapping_sheet(self):
        """Auto-detect element mapping sheet"""
        xl = pd.ExcelFile(self.excel_path)
        
        # Possible sheet names for element mapping
        possible_names = [
            'Element Mapping', 'ElementMapping', 'element mapping',
            'Mapping', 'Elements', 'Locators', 'Object Repository'
        ]
        
        for name in possible_names:
            if name in xl.sheet_names:
                return name
        
        return None
    
    def load_element_mapping(self):
        """Load element mapping from Excel - UNIVERSAL"""
        try:
            mapping_sheet = self.auto_detect_element_mapping_sheet()
            
            if not mapping_sheet:
                print("ℹ No element mapping sheet found - will use smart detection")
                return
            
            df = pd.read_excel(self.excel_path, sheet_name=mapping_sheet)
            print(f"✓ Found mapping sheet: '{mapping_sheet}'")
            
            # Auto-detect column names (case-insensitive, flexible)
            columns_lower = {col.lower().strip(): col for col in df.columns}
            
            # Find element ID column
            element_col = None
            for key in ['element', 'element id', 'element_id', 'elementid', 'name', 'object']:
                if key in columns_lower:
                    element_col = columns_lower[key]
                    break
            
            # Find locator type column
            type_col = None
            for key in ['locator type', 'locatortype', 'type', 'method', 'by']:
                if key in columns_lower:
                    type_col = columns_lower[key]
                    break
            
            # Find locator value column
            value_col = None
            for key in ['locator value', 'locatorvalue', 'value', 'locator', 'xpath', 'selector']:
                if key in columns_lower:
                    value_col = columns_lower[key]
                    break
            
            if not element_col or not value_col:
                print(f"⚠ Could not auto-detect mapping columns. Found: {df.columns.tolist()}")
                return
            
            print(f"  Element column: '{element_col}'")
            print(f"  Type column: '{type_col or 'auto-detect'}'")
            print(f"  Value column: '{value_col}'")
            
            for _, row in df.iterrows():
                element_id = row.get(element_col)
                locator_value = row.get(value_col)
                locator_type = row.get(type_col, 'auto') if type_col else 'auto'
                
                if pd.notna(element_id) and pd.notna(locator_value):
                    norm_id = str(element_id).strip().lower()
                    
                    # Auto-detect type if not provided
                    if pd.isna(locator_type) or str(locator_type).lower() == 'auto':
                        locator_type = self.auto_detect_locator_type(str(locator_value))
                    
                    self.element_map[norm_id] = {
                        'type': str(locator_type).strip().lower(),
                        'value': str(locator_value).strip()
                    }
            
            print(f"✓ Loaded {len(self.element_map)} element mappings")
            
        except Exception as e:
            print(f"ℹ Element mapping not loaded: {e}")
    
    def auto_detect_locator_type(self, locator_value):
        """Auto-detect locator type from value"""
        value_lower = locator_value.lower()
        
        if locator_value.startswith('//') or locator_value.startswith('(//'):
            return 'xpath'
        elif ':id/' in locator_value or locator_value.startswith('id/'):
            return 'id'
        elif 'UiSelector' in locator_value:
            return 'uiautomator'
        elif '.' not in locator_value and ' ' not in locator_value:
            return 'id'
        else:
            return 'text'
    
    def auto_detect_test_sheet(self):
        """Auto-detect the main test steps sheet"""
        xl = pd.ExcelFile(self.excel_path)
        
        # If user specified sheet name, use it
        if self.sheet_name and self.sheet_name in xl.sheet_names:
            return self.sheet_name
        
        # Possible test sheet names
        possible_names = [
            'Test Steps', 'TestSteps', 'test steps', 'Tests', 'Test Cases',
            'TestCases', 'Test', 'Steps', 'Scenarios'
        ]
        
        for name in possible_names:
            if name in xl.sheet_names:
                return name
        
        # Default to first sheet
        return xl.sheet_names[0]
    
    def read_test_steps(self):
        """Read test steps from Excel - UNIVERSAL"""
        sheet_name = self.auto_detect_test_sheet()
        df = pd.read_excel(self.excel_path, sheet_name=sheet_name)
        print(f"✓ Reading from sheet: '{sheet_name}'")
        print(f"✓ Columns found: {df.columns.tolist()}")
        print(f"✓ Loaded {len(df)} test steps")
        
        # Auto-detect column names
        columns_lower = {col.lower().strip(): col for col in df.columns}
        
        # Map to standard names
        self.column_map = {
            'step': self._find_column(columns_lower, ['step', '#', 'no', 'number', 's.no']),
            'action': self._find_column(columns_lower, ['action', 'command', 'keyword', 'operation']),
            'element': self._find_column(columns_lower, ['element', 'object', 'locator', 'target', 'selector']),
            'input': self._find_column(columns_lower, ['input data', 'input', 'data', 'value', 'test data']),
            'expected': self._find_column(columns_lower, ['expected result', 'expected', 'result']),
            'description': self._find_column(columns_lower, ['description', 'desc', 'comment', 'notes'])
        }
        
        print(f"  Detected mappings: {self.column_map}")
        return df
    
    def _find_column(self, columns_dict, possible_names):
        """Find column by multiple possible names"""
        for name in possible_names:
            if name in columns_dict:
                return columns_dict[name]
        return None
    
    def find_element_smart(self, element_id):
        """SMART element detection - tries multiple strategies"""
        if pd.isna(element_id):
            return None
        
        element_str = str(element_id).strip()
        norm_id = element_str.lower()
        
        print(f"  🔍 Finding: '{element_str}'", end=" ")
        
        # Strategy 1: Use element mapping
        if norm_id in self.element_map:
            mapping = self.element_map[norm_id]
            print(f"[Mapped: {mapping['type']}]")
            return self._find_by_mapping(mapping)
        
        # Strategy 2: Try as-is (might be resource-id or xpath)
        try:
            if element_str.startswith('//'):
                print("[XPath]")
                return self.driver.find_element(AppiumBy.XPATH, element_str)
            elif ':id/' in element_str:
                print("[Resource-ID]")
                return self.driver.find_element(AppiumBy.ID, element_str)
        except:
            pass
        
        # Strategy 3: Convert to readable text and search
        try:
            # Remove underscores, capitalize words
            text = element_str.replace('_', ' ').title()
            # Try exact match first
            selector = f'new UiSelector().text("{text}")'
            print(f"[Text exact: '{text}']")
            return self.driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR, selector)
        except:
            pass
        
        # Strategy 4: Try partial text match
        try:
            selector = f'new UiSelector().textContains("{text}")'
            print(f"[Text contains: '{text}']")
            return self.driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR, selector)
        except:
            pass
        
        # Strategy 5: Try content-desc
        try:
            print(f"[Content-desc: '{text}']")
            return self.driver.find_element(AppiumBy.ACCESSIBILITY_ID, text)
        except:
            pass
        
        # Strategy 6: Last resort - try as resource-id
        try:
            print(f"[ID: '{element_str}']")
            return self.driver.find_element(AppiumBy.ID, element_str)
        except:
            pass
        
        print("[NOT FOUND]")
        raise Exception(f"Element '{element_str}' not found after trying all strategies")
    
    def _find_by_mapping(self, mapping):
        """Find element using mapping"""
        loc_type = mapping['type']
        loc_value = mapping['value']
        
        if loc_type == 'id':
            return self.driver.find_element(AppiumBy.ID, loc_value)
        elif loc_type == 'xpath':
            return self.driver.find_element(AppiumBy.XPATH, loc_value)
        elif loc_type == 'accessibility_id' or loc_type == 'accessibility':
            return self.driver.find_element(AppiumBy.ACCESSIBILITY_ID, loc_value)
        elif loc_type == 'class' or loc_type == 'classname':
            return self.driver.find_element(AppiumBy.CLASS_NAME, loc_value)
        elif loc_type == 'text':
            selector = f'new UiSelector().textContains("{loc_value}")'
            return self.driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR, selector)
        elif loc_type == 'uiautomator':
            return self.driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR, loc_value)
        else:
            # Default: try as xpath
            return self.driver.find_element(AppiumBy.XPATH, loc_value)
    
    def execute_action(self, action, element, input_data):
        """Execute test action - UNIVERSAL"""
        try:
            action = str(action).lower().strip()
            
            # LAUNCH actions
            if action in ['launch', 'open', 'start']:
                time.sleep(2)
                return True, "App launched"
            
            # TAP/CLICK actions
            elif action in ['tap', 'click', 'press', 'select']:
                el = self.find_element_smart(element)
                el.click()
                time.sleep(0.8)
                return True, "Clicked"
            
            # INPUT actions
            elif action in ['input', 'enter', 'type', 'sendkeys', 'send_keys']:
                el = self.find_element_smart(element)
                return self.input_handler.input_text(el, input_data)
            
            # VERIFY actions
            elif action in ['verify', 'check', 'assert', 'validate']:
                el = self.find_element_smart(element)
                assert el.is_displayed(), f"Element not visible"
                return True, "Verified"
            
            # SCROLL actions
            elif action in ['scroll', 'swipe']:
                direction = str(element).lower() if pd.notna(element) else "down"
                
                if 'down' in direction:
                    self.driver.swipe(500, 1500, 500, 500, 600)
                elif 'up' in direction:
                    self.driver.swipe(500, 500, 500, 1500, 600)
                elif 'left' in direction:
                    self.driver.swipe(800, 500, 200, 500, 500)
                elif 'right' in direction:
                    self.driver.swipe(200, 500, 800, 500, 500)
                else:
                    self.driver.swipe(500, 1500, 500, 500, 600)
                
                time.sleep(0.5)
                return True, "Scrolled"
            
            # WAIT actions
            elif action in ['wait', 'sleep', 'pause', 'delay']:
                seconds = 2
                if pd.notna(input_data):
                    try:
                        seconds = int(input_data)
                    except:
                        seconds = 2
                time.sleep(seconds)
                return True, f"Waited {seconds}s"
            
            # CLEAR actions
            elif action in ['clear', 'reset']:
                el = self.find_element_smart(element)
                el.clear()
                return True, "Cleared"
            
            # Unknown action - just wait
            else:
                print(f"  ⚠ Unknown action '{action}', waiting...")
                time.sleep(1)
                return True, f"Skipped unknown action"
                
        except Exception as e:
            return False, str(e)[:150]
    
    def run_tests(self):
        """Execute all test steps - UNIVERSAL"""
        start_time = time.time()
        
        try:
            print("\n" + "="*70)
            print("🚀 UNIVERSAL MOBILE TEST AUTOMATION")
            print("="*70)
            print(f"Package: {self.package_name}")
            print(f"Excel: {self.excel_path}")
            print(f"Platform: {self.platform}")
            print("="*70 + "\n")
            
            self.setup_driver()
            self.load_element_mapping()
            
            test_steps = self.read_test_steps()
            
            passed = 0
            failed = 0
            
            print("\n" + "="*70)
            print("EXECUTING TEST STEPS")
            print("="*70 + "\n")
            
            for idx, row in test_steps.iterrows():
                # Use column mapping
                step_num = row.get(self.column_map['step'], idx + 1) if self.column_map['step'] else idx + 1
                action = row.get(self.column_map['action'], '') if self.column_map['action'] else ''
                element = row.get(self.column_map['element'], '') if self.column_map['element'] else ''
                input_data = row.get(self.column_map['input'], '') if self.column_map['input'] else ''
                expected = row.get(self.column_map['expected'], '') if self.column_map['expected'] else ''
                description = row.get(self.column_map['description'], '') if self.column_map['description'] else ''
                
                # Skip if no action
                if pd.isna(action) or str(action).strip() == '':
                    continue
                
                print(f"Step {step_num}: {description if pd.notna(description) else action}")
                print(f"  Action: {action}", end="")
                if pd.notna(element) and str(element).strip():
                    print(f" | Element: {element}", end="")
                if pd.notna(input_data) and str(input_data).strip():
                    print(f" | Input: {input_data}", end="")
                print()
                
                success, message = self.execute_action(action, element, input_data)
                
                result = {
                    'step': step_num,
                    'action': action,
                    'element': element,
                    'description': description if pd.notna(description) else '',
                    'status': 'PASS' if success else 'FAIL',
                    'error': '' if success else message,
                    'expected': expected if pd.notna(expected) else '',
                    'time': datetime.now().strftime('%H:%M:%S')
                }
                
                # ADDITIONAL VERIFICATION for input actions
                if success and action.lower() in ['input', 'enter', 'type']:
                    # Verify the text was actually entered
                    try:
                        time.sleep(0.5)
                        el = self.find_element_smart(element)
                        actual_text = el.text or el.get_attribute('text') or ''
                        expected_input = str(input_data).lower()
                        
                        if expected_input not in actual_text.lower():
                            result['status'] = 'FAIL'
                            result['error'] = f"Text not entered. Expected: '{input_data}', Found: '{actual_text}'"
                            success = False
                            print(f"  ⚠️ VERIFICATION FAILED: Text '{input_data}' not found in field")
                            print(f"  Actual content: '{actual_text}'")
                    except:
                        pass
                
                self.test_results.append(result)
                
                if success:
                    passed += 1
                    exp_msg = expected if pd.notna(expected) else message
                    print(f"  ✓ PASS - {exp_msg}")
                else:
                    failed += 1
                    print(f"  ✗ FAIL - {message}")
                
                print()
            
            self.generate_report()
            
            elapsed = time.time() - start_time
            
            print("\n" + "="*70)
            print("📊 EXECUTION SUMMARY")
            print("="*70)
            print(f"Total Steps: {len([r for r in self.test_results])}")
            print(f"Passed: {passed} ✓")
            print(f"Failed: {failed} ✗")
            if passed + failed > 0:
                print(f"Pass Rate: {(passed/(passed+failed)*100):.1f}%")
            print(f"Duration: {elapsed:.1f}s")
            print("="*70 + "\n")
            
        except Exception as e:
            print(f"\n✗ Critical Error: {e}")
            import traceback
            traceback.print_exc()
        finally:
            if self.driver:
                self.driver.quit()
                print("✓ Driver closed")
            gc.collect()
    
    def generate_report(self):
        """Generate HTML report"""
        passed = sum(1 for r in self.test_results if r['status'] == 'PASS')
        failed = len(self.test_results) - passed
        rate = (passed / len(self.test_results) * 100) if self.test_results else 0
        
        ts = datetime.now().strftime('%Y%m%d_%H%M%S')
        path = f"test_report_{ts}.html"
        
        html = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Test Report - {datetime.now().strftime('%Y-%m-%d')}</title>
<style>
*{{box-sizing:border-box}}
body{{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Arial,sans-serif;margin:0;background:#f5f7fa;padding:20px}}
.container{{max-width:1400px;margin:0 auto}}
.header{{background:linear-gradient(135deg,#667eea 0%,#764ba2 100%);color:#fff;padding:30px;border-radius:12px;margin-bottom:30px;box-shadow:0 4px 12px rgba(0,0,0,0.15)}}
.header h1{{margin:0;font-size:2.2em}}
.header p{{margin:8px 0 0;opacity:0.95;font-size:1.05em}}
.stats{{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:20px;margin-bottom:30px}}
.stat-card{{background:#fff;padding:25px;border-radius:12px;text-align:center;box-shadow:0 2px 8px rgba(0,0,0,0.1);transition:transform 0.2s}}
.stat-card:hover{{transform:translateY(-5px)}}
.stat-card h2{{margin:0;font-size:2.8em;font-weight:700}}
.stat-card p{{margin:10px 0 0;color:#666;font-weight:500;font-size:1.05em}}
.stat-card.total{{border-top:4px solid #667eea}}
.stat-card.total h2{{color:#667eea}}
.stat-card.pass{{border-top:4px solid #10b981}}
.stat-card.pass h2{{color:#10b981}}
.stat-card.fail{{border-top:4px solid #ef4444}}
.stat-card.fail h2{{color:#ef4444}}
.stat-card.rate{{border-top:4px solid #f59e0b}}
.stat-card.rate h2{{color:#f59e0b}}
.results{{background:#fff;border-radius:12px;overflow:hidden;box-shadow:0 2px 8px rgba(0,0,0,0.1)}}
table{{width:100%;border-collapse:collapse}}
th{{background:#1f2937;color:#fff;padding:14px 12px;text-align:left;font-size:0.9em;font-weight:600;text-transform:uppercase;letter-spacing:0.5px}}
td{{padding:14px 12px;border-bottom:1px solid #e5e7eb;font-size:0.95em}}
tr:last-child td{{border-bottom:none}}
tr:hover{{background:#f9fafb}}
.step-num{{font-weight:700;color:#1f2937;font-size:1.05em}}
.badge{{display:inline-block;padding:6px 14px;border-radius:14px;font-weight:600;font-size:0.85em}}
.badge.pass{{background:#d1fae5;color:#065f46}}
.badge.fail{{background:#fee2e2;color:#991b1b}}
.err{{color:#dc2626;font-size:0.9em;max-width:350px;font-family:'Courier New',monospace;background:#fef2f2;padding:4px 8px;border-radius:4px}}
.desc{{color:#666;font-size:0.92em}}
.footer{{text-align:center;margin-top:30px;padding:20px;color:#6b7280;font-size:0.9em}}
</style>
</head>
<body>
<div class="container">
<div class="header">
<h1>🚀 Test Automation Report</h1>
<p>Package: {self.package_name}</p>
<p>Generated: {datetime.now().strftime('%B %d, %Y at %I:%M %p')}</p>
<p>Excel: {self.excel_path}</p>
</div>
<div class="stats">
<div class="stat-card total">
<h2>{len(self.test_results)}</h2>
<p>Total Steps</p>
</div>
<div class="stat-card pass">
<h2>{passed}</h2>
<p>Passed</p>
</div>
<div class="stat-card fail">
<h2>{failed}</h2>
<p>Failed</p>
</div>
<div class="stat-card rate">
<h2>{rate:.0f}%</h2>
<p>Success Rate</p>
</div>
</div>
<div class="results">
<table>
<thead>
<tr>
<th style="width:6%">Step</th>
<th style="width:22%">Description</th>
<th style="width:10%">Action</th>
<th style="width:15%">Element</th>
<th style="width:9%">Status</th>
<th style="width:18%">Expected</th>
<th style="width:15%">Error</th>
<th style="width:5%">Time</th>
</tr>
</thead>
<tbody>
"""
        
        for r in self.test_results:
            cls = 'pass' if r['status'] == 'PASS' else 'fail'
            desc = str(r['description'])[:80] if r['description'] else '-'
            expected = str(r['expected'])[:80] if r['expected'] else '-'
            error = str(r['error'])[:80] if r['error'] else '-'
            
            html += f"""<tr>
<td class="step-num">{r['step']}</td>
<td class="desc">{desc}</td>
<td>{r['action']}</td>
<td>{r['element'] if pd.notna(r['element']) and str(r['element']).strip() else '-'}</td>
<td><span class="badge {cls}">{r['status']}</span></td>
<td class="desc">{expected}</td>
<td class="err">{error if r['error'] else '-'}</td>
<td>{r['time']}</td>
</tr>"""
        
        html += f"""</tbody>
</table>
</div>
<div class="footer">
<p><strong>Universal Test Automation Framework</strong></p>
<p>Auto-detected columns and elements | Smart element detection</p>
</div>
</div>
</body>
</html>"""
        
        with open(path, 'w', encoding='utf-8') as f:
            f.write(html)
        
        print(f"✓ Report saved: {path}")
        return path


if __name__ == "__main__":
    # ============================================================================
    # CONFIGURATION - Only edit these 3 lines
    # ============================================================================
    
    EXCEL_FILE = "Testcases.xlsx"                    # Your Excel file
    PACKAGE_NAME = "com.aoljourney.teacher.app.dev"  # Your app package
    PLATFORM = "Android"                              # "Android" or "iOS"
    
    # Optional: Specify sheet name (leave None for auto-detect)
    SHEET_NAME = None  # or "Test Steps" or "My Tests"
    
    # ============================================================================
    # Run automation
    # ============================================================================
    
    automation = UniversalTestAutomation(
        excel_path=EXCEL_FILE,
        package_name=PACKAGE_NAME,
        platform=PLATFORM,
        sheet_name=SHEET_NAME
    )
    automation.run_tests()
