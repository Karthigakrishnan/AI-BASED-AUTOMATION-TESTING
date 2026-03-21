import time
import logging
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from agent import run as run_agent
from config import EXCEL_FILE_PATH

class ExcelChangeHandler(FileSystemEventHandler):
    """Handles file system events for the Excel test case file."""
    
    def __init__(self):
        self.last_triggered: float = 0.0
        self.debounce_seconds = 2  # Prevent multiple triggers for a single save

    def on_modified(self, event):
        if event.src_path.endswith(EXCEL_FILE_PATH):
            current_time = time.time()
            if current_time - self.last_triggered > self.debounce_seconds:
                print(f"\n[Watcher] Detected change in {EXCEL_FILE_PATH}. Triggering automation...")
                self.last_triggered = current_time
                try:
                    run_agent()
                except Exception as e:
                    print(f"[Watcher] Error during execution: {e}")

def start_watcher():
    print(f"👀 Monitoring {EXCEL_FILE_PATH} for changes...")
    event_handler = ExcelChangeHandler()
    observer = Observer()
    observer.schedule(event_handler, path=".", recursive=False)
    observer.start()
    
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
        print("\nStopping watcher...")
    observer.join()

if __name__ == "__main__":
    print("="*70)
    print("AI MOBILE TEST AUTOMATION PLATFORM (LangGraph Runner)")
    print("="*70)
    print(f"Excel: {EXCEL_FILE_PATH}")
    print("="*70)
    
    try:
        # Initial run
        print("Initial test run...")
        run_agent()
        
        # Start watching for changes
        start_watcher()
        
    except KeyboardInterrupt:
        print("\n\nStopped by user")
    except Exception as e:
        print(f"\nCRITICAL ERROR: {e}")
        import traceback
        traceback.print_exc()
        import sys
        sys.exit(1)