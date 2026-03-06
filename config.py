import os
from dotenv import load_dotenv

# SDK Settings
os.environ["ANDROID_HOME"] = r"C:\Users\HP\AppData\Local\Android\Sdk"
os.environ["PATH"] += os.pathsep + os.path.join(os.environ["ANDROID_HOME"], "platform-tools")

# Load credentials from .env
load_dotenv()

# Appium Settings
APPIUM_SERVER = os.getenv("APPIUM_SERVER", "http://127.0.0.1:4723")
DEVICE_CAPS = {
    "platformName": "Android",
    "automationName": "uiautomator2",
    "deviceName": "Android Device",   # Generic name for real device
    "udid": "SK79LZKVHMKJD6IV",  # Run 'adb devices' in terminal to find this
    "appPackage": "com.aoljourney.teacher.app",
    "appActivity": "com.aoljourney.teacher.app.MainActivity",     # Find this using the [app_info_guide.md](file:///C:/Users/HP/.gemini/antigravity/brain/cd6a98d0-f897-43df-912e-756d66b4a6ed/app_info_guide.md)
    "noReset": True,
    "ensureWebviewsHavePages": True,
    "nativeWebScreenshot": True,
    "newCommandTimeout": 3600,
    "connectHardwareKeyboard": True
}

# AI Settings
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
MODEL_NAME = "llama-3.3-70b-versatile" # Or your preferred Groq model like 'llama-3.1-70b-versatile'

# Platform Settings
EXCEL_FILE_PATH = "mobile_app_test_cases.xlsx"
REPORT_OUTPUT_DIR = "reports"
LOG_FILE = "execution.log"

# Ensure directories exist
if not os.path.exists(REPORT_OUTPUT_DIR):
    os.makedirs(REPORT_OUTPUT_DIR)