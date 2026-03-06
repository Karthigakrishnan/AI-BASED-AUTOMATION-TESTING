import sys
from automation_runner import start_watcher
from config import EXCEL_FILE_PATH

def main():
    print("====================================================")
    print("🚀 Industry-Ready AI Mobile Test Automation Platform")
    print("====================================================")
    print("System is now running in continuous-watch mode.")
    print(f"Modify '{EXCEL_FILE_PATH}' to trigger automatic test execution.")
    print("Press Ctrl+C to stop.")
    
    try:
        from agent import run as run_agent
        print("🚀 Initializing first run...")
        run_agent()
        start_watcher()
    except Exception as e:
        print(f"CRITICAL ERROR: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
