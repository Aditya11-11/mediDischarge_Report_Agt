# 🏥 AI Discharge Summary Agent

Welcome to the **AI Discharge Summary Agent**! This intelligent, modular application is designed to transform unstructured and messy hospital notes into highly structured, clinically-safe discharge summaries. 

By leveraging advanced reasoning agents (ReAct) and state-of-the-art Large Language Models, this tool significantly reduces the administrative burden on healthcare professionals, allowing them to focus more on patient care.

## ✨ Key Features
- **Intelligent ReAct Agent Loop**: Dynamically reasons and extracts vital clinical information.
- **Interactive Web Interface**: A sleek, user-friendly Gradio UI ready for deployment on Hugging Face Spaces.
- **Safety & Grounding First**: Built-in guardrails and conflict-detection mechanisms ensure that generated summaries are hallucination-free and clinically reliable.
- **Transparent Execution**: Watch the agent "think" in real-time with the detailed execution trace log.
- **Self-Improving Learning Loop**: Incorporates simulated doctor feedback to continually enhance summary drafts.

## 📁 Repository Structure
```text
PDAgent/
├── app.py                # Gradio Web Interface (HF Spaces entrypoint)
├── main.py               # CLI Entry point for local testing
├── config.py             # Global application settings
├── src/
│   ├── agent/            # Core ReAct reasoning logic & specialized Prompts
│   ├── tools/            # Clinical extractors, PDF parsers, & Safety utilities
│   ├── models/           # Strict Data schemas (Pydantic)
│   └── learning/         # Evaluation mechanisms & Simulator logic
```

## 🚀 Getting Started

### Prerequisites
Make sure you have Python 3.9+ installed. You will also need a Hugging Face Access Token to use the LLMs.

### Local Setup
1. Clone this repository and navigate into the directory.
2. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Set up your environment variables. Create a `.env` file in the root directory and add your Hugging Face token:
   ```env
   HF_TOKEN=your_hugging_face_token_here
   ```

### 🖥️ Usage

#### Running the Web UI (Local & Hugging Face Spaces)
The most intuitive way to use the agent is through its web interface. Start the Gradio app:
```bash
python app.py
```
*This will open a local web server (usually at `http://localhost:7860`). You can upload a PDF and watch the agent generate a structured summary!*

#### Command Line Interface (CLI)
If you prefer testing or processing files in bulk via the terminal:
```bash
python main.py --pdf "patient.pdf"
```
To run it with the evaluation/learning loop enabled:
```bash
python main.py --pdf "patient.pdf" --eval
```

## 🤝 Contributing
Contributions, issues, and feature requests are welcome! Let's work together to make clinical documentation effortless.
