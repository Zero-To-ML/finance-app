"""
ai_module.py — Gemini AI integration for AI Personal Finance Copilot
UPDATED: Uses google-genai SDK (no 404 errors, no deprecation issues)
"""

import re
from google import genai

# ── Global client ─────────────────────────────────────────────
_client = None


def configure_gemini(api_key: str) -> bool:
    global _client
    try:
        _client = genai.Client(api_key=api_key)
        return True
    except Exception as e:
        _client = None
        raise ConnectionError(f"Failed to configure Gemini API: {e}")


def _get_client():
    if _client is None:
        raise RuntimeError(
            "Gemini is not configured. Please enter your API key in the sidebar."
        )
    return _client


# ── Categories ────────────────────────────────────────────────
CATEGORIES = [
    "Food",
    "Travel",
    "Shopping",
    "Bills",
    "Healthcare",
    "Entertainment",
    "Others",
]


# ── Categorization ────────────────────────────────────────────
def categorize_transactions(descriptions: list[str]) -> list[str]:
    if not descriptions:
        return []

    client = _get_client()

    numbered = "\n".join(f"{i+1}. {desc}" for i, desc in enumerate(descriptions))

    prompt = f"""You are a financial transaction categorizer.

Categorize each transaction into EXACTLY one of these categories:
Food, Travel, Shopping, Bills, Healthcare, Entertainment, Others

Transactions:
{numbered}

Respond ONLY in this format:
1. Category
2. Category
"""

    try:
        response = client.models.generate_content(
            model="gemini-3-flash-preview",
            contents=prompt,
        )

        raw = response.text.strip()

        categories = []
        for line in raw.split("\n"):
            match = re.match(r"^\d+\.\s*(.+)$", line.strip())
            if match:
                cat = match.group(1).strip().title()
                if cat not in CATEGORIES:
                    cat = "Others"
                categories.append(cat)

        if len(categories) != len(descriptions):
            return ["Others"] * len(descriptions)

        return categories

    except Exception:
        return ["Others"] * len(descriptions)


# ── System Prompt ─────────────────────────────────────────────
SYSTEM_PROMPT = """You are an expert AI Personal Finance Copilot.

- Be helpful, practical, and data-driven
- Give clear insights and actionable advice
- Use bullet points when needed
- Answer affordability with YES/NO + reason
"""


# ── Chat Assistant ────────────────────────────────────────────
def ask_ai(
    user_message: str,
    context: str,
    chat_history: list[dict],
    summary: dict,
) -> str:
    client = _get_client()

    # Decision Engine
    affordability_note = ""
    match = re.search(
        r"(?:afford|buy|purchase|spend)\D*[₹$€£]?\s*([\d,]+)",
        user_message,
        re.IGNORECASE,
    )

    if match and summary:
        try:
            amount = float(match.group(1).replace(",", ""))
            savings = summary.get("estimated_savings", 0)

            if amount <= savings * 0.5:
                verdict = "YES — comfortably affordable"
            elif amount <= savings:
                verdict = "YES — but will impact savings"
            else:
                verdict = "NO — not advisable"

            affordability_note = f"\nDecision: {verdict} for ₹{amount:,.0f}"
        except:
            pass

    # History
    history_text = ""
    for msg in chat_history[-5:]:
        role = "User" if msg["role"] == "user" else "Assistant"
        history_text += f"{role}: {msg['content']}\n"

    prompt = f"""{SYSTEM_PROMPT}

=== DATA ===
{context if context else "No financial data available."}

{affordability_note}

=== HISTORY ===
{history_text if history_text else "No previous conversation."}

=== QUESTION ===
{user_message}
"""

    try:
        response = client.models.generate_content(
            model="gemini-3-flash-preview",
            contents=prompt,
        )
        return response.text.strip()
    except Exception as e:
        return f"⚠️ Error: {str(e)}"


# ── Financial Overview ────────────────────────────────────────
def generate_financial_overview(context: str) -> str:
    client = _get_client()

    prompt = f"""Analyze this financial data and give 4 short insights:

{context}

Focus on:
- Spending pattern
- Top category
- One positive
- One improvement suggestion
"""

    try:
        response = client.models.generate_content(
            model="gemini-3-flash-preview",
            contents=prompt,
        )
        return response.text.strip()
    except Exception as e:
        return f"Could not generate overview: {e}"