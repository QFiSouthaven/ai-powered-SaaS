# AIP: Agentic Interoperability Protocol Framework

This project is a functional scaffold for a Multi-Agent System (MAS) in Python. It uses a central message broker to facilitate communication between independent AI agents.

## Setup Instructions

1.  **Create a Python Virtual Environment (Recommended):**
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```

2.  **Install Dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

3.  **Configure API Keys:**
    -   Create a new file named `.env` by copying `.env.example`.
    -   Open the `.env` file and paste your actual API keys.

4.  **Authenticate Google Cloud (for Gemini):**
    If you are using a service account, configure it as needed. For user accounts, run the following command and follow the prompts:
    ```bash
    gcloud auth application-default login
    ```

## Execution

Once setup is complete, run the main orchestrator from your terminal:
```bash
python main.py
