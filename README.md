# 💸 AI Personal Finance Copilot

An intelligent fintech assistant that analyzes your spending data and provides
AI-powered financial guidance — built with Streamlit + Google Gemini.

---

## ✨ Features

- **CSV Upload** — import transactions (Date, Description, Amount)
- **AI Categorization** — Gemini auto-labels every transaction (Food, Travel, Shopping, Bills, etc.)
- **Dashboard** — KPI cards, category donut chart, monthly trend bar chart
- **AI Chat** — ChatGPT-style interface for natural language finance questions
- **Decision Engine** — affordability calculator with YES/NO verdicts
- **Financial Overview** — instant AI health summary on upload
- **Memory** — full multi-turn conversation context

---

## ⚙️ Setup Instructions

### 1. Clone / download the project

```bash
# If you cloned via git:
cd ai_finance_copilot
```

### 2. Create a virtual environment (recommended)

```bash
python -m venv venv

# Activate:
# macOS/Linux:
source venv/bin/activate

# Windows:
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Get your FREE Gemini API key

1. Go to **https://aistudio.google.com/app/apikey**
2. Sign in with your Google account
3. Click **"Create API Key"**
4. Copy the key (starts with `AIza...`)

> ✅ The free tier is sufficient — no billing required.

### 5. Run the app

```bash
streamlit run main.py
```

The app will open at **http://localhost:8501**

### 6. Using the app

1. Paste your Gemini API key in the **sidebar**
2. Upload a CSV file **or** download the sample CSV to try it out
3. Watch the AI categorize your transactions and generate insights
4. Ask questions in the chat — examples:
   - *"How much did I spend this month?"*
   - *"Where am I overspending?"*
   - *"Can I afford a ₹20000 purchase?"*
   - *"Give me savings advice"*

---

## 📁 Project Structure

```
ai_finance_copilot/
├── main.py           # Streamlit UI — dashboard, charts, chat interface
├── utils.py          # Data processing — CSV loading, cleaning, summaries
├── ai_module.py      # Gemini integration — categorization, chat, overview
├── requirements.txt  # Python dependencies
└── README.md         # This file
```

---

## 📊 CSV Format

Your CSV must have these three columns (header names are case-insensitive):

```csv
Date,Description,Amount
2024-01-05,Swiggy Food Order,450
2024-01-08,Amazon Shopping,1200
2024-01-10,Electricity Bill,1800
```

- **Date** — any standard date format (YYYY-MM-DD, DD/MM/YYYY, etc.)
- **Description** — merchant name or transaction label
- **Amount** — numeric value (currency symbols like ₹ $ are automatically stripped)

---

## 🔧 Troubleshooting

| Issue | Fix |
|-------|-----|
| `ModuleNotFoundError` | Run `pip install -r requirements.txt` |
| `Failed to configure Gemini` | Check your API key at aistudio.google.com |
| CSV parse error | Ensure columns are named Date, Description, Amount |
| Charts not showing | Ensure the CSV has data for multiple months/categories |

---

## ⚠️ Disclaimer

This application is for **informational and educational purposes only**.
It does not constitute financial advice. Always consult a qualified financial
advisor for investment and money management decisions.
