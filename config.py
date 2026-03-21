import os
from dotenv import load_dotenv

# SDK Settings
os.environ["ANDROID_HOME"] = r"C:\Users\HP\AppData\Local\Android\Sdk"
os.environ["PATH"] += os.pathsep + os.path.join(os.environ["ANDROID_HOME"], "platform-tools")

# Load credentials from .env, overriding system environment variables if present
load_dotenv(override=True)

# Appium Settings
APPIUM_SERVER = os.getenv("APPIUM_SERVER", "http://127.0.0.1:4723")
DEVICE_CAPS = {
    "platformName": "Android",
    "automationName": "uiautomator2",
    "deviceName": "Android Device",   # Generic name for real device
    "udid": "SK79LZKVHMKJD6IV",  # Run 'adb devices' in terminal to find this
    "appPackage": "com.aoljourney.teacher.app.dev",
    "appActivity": "com.aoljourney.teacher.app.MainActivity",     # Find this using the [app_info_guide.md](file:///C:/Users/HP/.gemini/antigravity/brain/cd6a98d0-f897-43df-912e-756d66b4a6ed/app_info_guide.md)
    "noReset": True,
    "ensureWebviewsHavePages": True,
    "newCommandTimeout": 3600,
    "connectHardwareKeyboard": True
}

# AI Settings
AI_PROVIDER = os.getenv("AI_PROVIDER", "sarvam")  # options: groq, ollama, anthropic, sarvam
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
SARVAM_API_KEY = os.getenv("SARVAM_API_KEY")
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434/v1")

if AI_PROVIDER == "ollama":
    MODEL_NAME = os.getenv("OLLAMA_MODEL", "llama3")
elif AI_PROVIDER == "anthropic":
    MODEL_NAME = os.getenv("ANTHROPIC_MODEL", "claude-3-5-sonnet-20240620")
elif AI_PROVIDER == "sarvam":
    MODEL_NAME = os.getenv("SARVAM_MODEL", "sarvam-1")
else:
    MODEL_NAME = "llama-3.3-70b-versatile" # Default Groq Llama model

# Platform Settings
EXCEL_FILE_PATH = "TestcasesF.xlsx"
REPORT_OUTPUT_DIR = "reports"
LOG_FILE = "execution.log"

# Ensure directories exist
if not os.path.exists(REPORT_OUTPUT_DIR):
    os.makedirs(REPORT_OUTPUT_DIR)