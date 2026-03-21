# 🚀 AI-Powered Mobile Test Automation Framework

An advanced, intelligent mobile test automation platform orchestrated by **LangGraph** and powered by **Large Language Models** (Anthropic, Groq, Sarvam). Designed specifically for volatile React Native and Android mobile applications, this framework effortlessly translates plain-English test cases from Excel into autonomous, self-healing Appium interactions.

---

## 🧠 Core AI Architecture

Rather than relying strictly on fragile, hardcoded element IDs that break every time a developer updates the app, this framework uses a dynamic **Hybrid State-Machine Engine**:

1. **Autonomous "Self-Healing" Engine**: 
   If an element vanishes mid-test or a UI update breaks an XPath, the framework intercepts the crash. It immediately sends the live XML dump of the screen back to the LLM agent, which autonomously designs an alternative click strategy to keep the test alive without human intervention.
   
2. **LangGraph State-Machine Orchestration**: 
   Every test step flows through intelligent decision nodes (`Plan ➔ Execute ➔ Validate ➔ Heal`). The framework dynamically evaluates exactly what to do next based on the mathematical outcome of the previous step.
   
3. **Semantic UI Planning (Vision without Vision)**: 
   By feeding the LLM the raw structural XML (`ui_hierarchy.xml`) of the mobile app's current screen, the AI can read the semantic context of the app just like a human tester, deducing where elements are organically.
   
4. **Hybrid Speed Optimization**: 
   Fully AI-driven tests are slow. This framework is hyper-optimized to parse up to 95% of your test suite using blazing-fast, rule-based Python execution (in milliseconds) via `locators.json`, and intrinsically holds the AI engines in reserve as an autonomous safety net.

---

## ✨ Features

* **Intelligent Auto-Tap Framework**: The script automatically detects search inputs, types your query, natively manages the Android OS keyboard to prevent overlay obstruction, and autonomously scans the screen to click the first matching result.
* **React Native Canvas Bypass**: Effortlessly handles Android Material DatePickers by tunneling absolute hardware-level physical coordinates (`mobile: clickGesture`) to bypass accessibility blockers.
* **Universal Excel Parsing**: Write your tests in Excel. The Python backend auto-detects your columns (`Step`, `Action`, `Element`, `Input`, `Expected Result`) and flawlessly converts them into live test actions.
* **Live Streamlit Dashboard**: A beautiful, real-time analytics dashboard rendering live Expected vs. Actual output comparisons straight from the execution engine.

---

## 🛠️ Tech Stack

* **Language**: Python 3.x
* **Mobile Driver**: Appium (UiAutomator2)
* **AI Orchestration**: LangGraph, LangChain
* **LLM Providers**: Anthropic Claude, Groq Llama 3, Sarvam API, local Ollama
* **Data & UI**: Pandas, Streamlit

---

## 🚀 Installation & Setup

1. **Clone the Repository**
   ```bash
   git clone https://github.com/Karthigakrishnan/AI-BASED-AUTOMATION-TESTING.git
   cd AI-BASED-AUTOMATION-TESTING
   ```

2. **Install Dependencies**
   Install the required Python packages:
   ```bash
   pip install appium-python-client pandas streamlit langgraph langchain python-dotenv watchdog jinja2
   ```

3. **Configure Environment Variables**
   Create a `.env` file in the root directory and add your AI API keys:
   ```env
   GROQ_API_KEY=your_groq_key_here
   ANTHROPIC_API_KEY=your_anthropic_key_here
   SARVAM_API_KEY=your_sarvam_key_here
   ```

4. **Configure the Target Device**
   Open `config.py` and ensure the `DEVICE_CAPS` dictionary points to your active Android device's `udid` (found via `adb devices`) and target `appPackage`.

---

## 📱 How to Run

### 1. Start the Automation Engine
The watcher script will load your `TestcasesF.xlsx` file and execute the unified testing suite on your live smartphone/emulator.
```bash
python run_automation.py
```

### 2. View the Live Analytics Dashboard
Open a new terminal window and launch the Streamlit frontend. Watch your execution reports stream in with full expected vs. actual data metric filtering.
```bash
streamlit run dashboard.py
```

---

## 📂 Project Structure

* `agent.py`: The LangGraph state-controller and execution loop orchestrator.
* `graph/automation_graph.py`: Defines the node pathways (`planar`, `tool`, `validation`, `heal`).
* `universal_automation.py`: The blazing-fast deterministic fallback runner.
* `tools/`: The isolated tool plugins (`mobile_tool.py`, `validation_tool.py`, `reporting_tool.py`) the LLM uses to interact with the physical world.
* `dashboard.py`: The live Streamlit frontend.
