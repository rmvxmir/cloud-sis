# AI Ticket Triage Assistant

A Streamlit web app that automatically triages internal infrastructure service requests using the Gemini API.

## What it does

Paste any raw service ticket and the system will:
1. Classify the request type (`access_request`, `config_change_request`, `new_employee_onboarding`)
2. Extract key fields (requester, system, urgency, etc.)
3. Check completeness — identify missing required information
4. Detect ambiguity — flag unclear or contradictory points
5. Decide the fulfillment path: **Automate / Human Review / Needs Clarification**
6. Draft a professional reply to the submitter

> The AI does **not** execute any action. It only triages and recommends.

## Setup

### 1. Get a Gemini API key
Go to [https://aistudio.google.com/app/apikey](https://aistudio.google.com/app/apikey) and create a free API key.

### 2. Configure environment
```bash
cp .env.example .env
# Open .env and paste your key:
# GEMINI_API_KEY=your-key-here
```

### 3. Install dependencies
```bash
pip3 install -r requirements.txt
```

### 4. Run the app
```bash
streamlit run app.py
```

Open [http://localhost:8501](http://localhost:8501) in your browser.
