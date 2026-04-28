"""
main.py — AI Personal Finance Copilot
Streamlit UI: sidebar upload, chat interface, dashboard visualizations.
"""

import io
import time
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
import markdown

from utils import load_and_clean_csv, generate_summary, build_context_string, generate_sample_csv
from ai_module import configure_gemini, categorize_transactions, ask_ai, generate_financial_overview


# ══════════════════════════════════════════════════════════════════════════════
# Page config
# ══════════════════════════════════════════════════════════════════════════════
st.set_page_config(
    page_title="AI Finance Copilot",
    page_icon="💸",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ══════════════════════════════════════════════════════════════════════════════
# Custom CSS — dark fintech aesthetic
# ══════════════════════════════════════════════════════════════════════════════
st.markdown("""
<style>
/* ── Google Fonts ── */
@import url('https://fonts.googleapis.com/css2?family=DM+Mono:wght@300;400;500&family=Syne:wght@400;600;700;800&family=Inter:wght@300;400;500&display=swap');

/* ── Root variables ── */
:root {
    --bg-primary: #0a0d14;
    --bg-card: #111520;
    --bg-card-hover: #161b2e;
    --accent-teal: #00e5c3;
    --accent-purple: #7c6fcd;
    --accent-amber: #f5a623;
    --text-primary: #e8eaf6;
    --text-secondary: #8b9dc3;
    --border: rgba(0, 229, 195, 0.12);
    --shadow: 0 4px 24px rgba(0,0,0,0.4);
}

/* ── Base ── */
.stApp { background-color: var(--bg-primary); font-family: 'Inter', sans-serif; }
.stApp > header { background: transparent; }

/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0d1119 0%, #111827 100%);
    border-right: 1px solid var(--border);
}
[data-testid="stSidebar"] * { color: var(--text-primary) !important; }

/* ── Title ── */
.copilot-title {
    font-family: 'Syne', sans-serif;
    font-size: 2.4rem;
    font-weight: 800;
    background: linear-gradient(135deg, #00e5c3 0%, #7c6fcd 50%, #f5a623 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    letter-spacing: -0.03em;
    line-height: 1.1;
    margin-bottom: 0.2rem;
}
.copilot-subtitle {
    font-family: 'DM Mono', monospace;
    font-size: 0.75rem;
    color: var(--text-secondary);
    letter-spacing: 0.15em;
    text-transform: uppercase;
}

/* ── Metric cards ── */
.metric-card {
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 1.2rem 1.4rem;
    transition: all 0.2s ease;
}
.metric-card:hover { border-color: rgba(0,229,195,0.3); background: var(--bg-card-hover); }
.metric-label {
    font-family: 'DM Mono', monospace;
    font-size: 0.7rem;
    color: var(--text-secondary);
    text-transform: uppercase;
    letter-spacing: 0.12em;
    margin-bottom: 0.4rem;
}
.metric-value {
    font-family: 'Syne', sans-serif;
    font-size: 1.6rem;
    font-weight: 700;
    color: var(--accent-teal);
}
.metric-sub {
    font-size: 0.72rem;
    color: var(--text-secondary);
    margin-top: 0.2rem;
}

/* ── Chat container ── */
.chat-wrapper {
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: 16px;
    padding: 1.5rem;
    min-height: 400px;
    max-height: 520px;
    overflow-y: auto;
    margin-bottom: 1rem;
}

/* ── Chat bubbles ── */
.msg-user {
    display: flex;
    justify-content: flex-end;
    margin: 0.75rem 0;
}
.msg-ai {
    display: flex;
    justify-content: flex-start;
    margin: 0.75rem 0;
}
.bubble-user {
    background: linear-gradient(135deg, #00e5c3, #00b39e);
    color: #0a0d14;
    border-radius: 18px 18px 4px 18px;
    padding: 0.75rem 1.1rem;
    max-width: 75%;
    font-size: 0.9rem;
    font-weight: 500;
    line-height: 1.5;
}
.bubble-ai {
    background: var(--bg-card-hover);
    border: 1px solid var(--border);
    color: var(--text-primary);
    border-radius: 18px 18px 18px 4px;
    padding: 0.75rem 1.1rem;
    max-width: 80%;
    font-size: 0.88rem;
    line-height: 1.6;
}
.avatar {
    width: 32px; height: 32px;
    border-radius: 50%;
    display: flex; align-items: center; justify-content: center;
    font-size: 1rem;
    flex-shrink: 0;
}
.avatar-ai {
    background: linear-gradient(135deg, var(--accent-teal), var(--accent-purple));
    margin-right: 0.6rem;
}
.avatar-user {
    background: var(--accent-purple);
    margin-left: 0.6rem;
}

/* ── Section headers ── */
.section-header {
    font-family: 'Syne', sans-serif;
    font-size: 1.1rem;
    font-weight: 700;
    color: var(--text-primary);
    border-left: 3px solid var(--accent-teal);
    padding-left: 0.75rem;
    margin: 1.5rem 0 1rem;
    letter-spacing: -0.01em;
}

/* ── Suggestion chips ── */
.chip-row { display: flex; flex-wrap: wrap; gap: 0.5rem; margin: 0.75rem 0; }
.chip {
    background: rgba(0,229,195,0.08);
    border: 1px solid rgba(0,229,195,0.2);
    color: var(--accent-teal);
    border-radius: 999px;
    padding: 0.35rem 0.9rem;
    font-size: 0.78rem;
    cursor: pointer;
    font-family: 'DM Mono', monospace;
    transition: all 0.15s;
}
.chip:hover { background: rgba(0,229,195,0.18); }

/* ── Overview box ── */
.overview-box {
    background: linear-gradient(135deg, rgba(0,229,195,0.06), rgba(124,111,205,0.06));
    border: 1px solid rgba(0,229,195,0.15);
    border-radius: 12px;
    padding: 1.2rem 1.4rem;
    margin-bottom: 1.5rem;
}

/* ── Streamlit overrides ── */
.stTextInput > div > div > input {
    background: #161b2e !important;
    border: 1px solid var(--border) !important;
    border-radius: 12px !important;
    color: var(--text-primary) !important;
    font-family: 'Inter', sans-serif !important;
    padding: 0.75rem 1rem !important;
}
.stTextInput > div > div > input:focus {
    border-color: var(--accent-teal) !important;
    box-shadow: 0 0 0 2px rgba(0,229,195,0.15) !important;
}
.stButton > button {
    background: linear-gradient(135deg, #00e5c3, #00b39e) !important;
    color: #0a0d14 !important;
    border: none !important;
    border-radius: 10px !important;
    font-family: 'Syne', sans-serif !important;
    font-weight: 700 !important;
    letter-spacing: 0.02em !important;
    padding: 0.6rem 1.4rem !important;
    transition: all 0.2s !important;
}
.stButton > button:hover { opacity: 0.88 !important; transform: translateY(-1px) !important; }
div[data-testid="stAlert"] { border-radius: 10px !important; }
.stDataFrame { border-radius: 10px; overflow: hidden; }
/* Spinner */
.stSpinner > div { border-top-color: var(--accent-teal) !important; }
</style>
""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# Session state initialisation
# ══════════════════════════════════════════════════════════════════════════════
def init_state():
    defaults = {
        "gemini_ready": False,
        "df": None,
        "summary": {},
        "context_str": "",
        "chat_history": [],
        "overview_shown": False,
        "api_key": "",
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

init_state()


# ══════════════════════════════════════════════════════════════════════════════
# Sidebar
# ══════════════════════════════════════════════════════════════════════════════
with st.sidebar:
    st.markdown("""
    <div style='text-align:center; padding: 1rem 0;'>
        <div style='font-size:2.5rem;'>💸</div>
        <div style='font-family:Syne,sans-serif; font-weight:800; font-size:1.1rem; 
             color:#00e5c3; letter-spacing:-0.02em;'>Finance Copilot</div>
        <div style='font-family:DM Mono,monospace; font-size:0.65rem; 
             color:#8b9dc3; text-transform:uppercase; letter-spacing:0.1em;'>
             Powered by Gemini AI</div>
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    # ── API Key ──────────────────────────────────────────────────────────
    st.markdown("**🔑 Gemini API Key**")
    api_key_input = st.text_input(
        "API Key",
        type="password",
        placeholder="AIza...",
        label_visibility="collapsed",
        value=st.session_state.api_key,
    )

    if api_key_input and api_key_input != st.session_state.api_key:
        st.session_state.api_key = api_key_input
        with st.spinner("Connecting to Gemini..."):
            try:
                configure_gemini(api_key_input)
                st.session_state.gemini_ready = True
                st.success("✅ Gemini connected!")
            except Exception as e:
                st.session_state.gemini_ready = False
                st.error(f"❌ {e}")

    if st.session_state.gemini_ready:
        st.markdown(
            '<div style="color:#00e5c3; font-size:0.8rem; font-family:DM Mono,monospace;">'
            '● AI Online</div>',
            unsafe_allow_html=True
        )
    else:
        st.markdown(
            '<div style="color:#8b9dc3; font-size:0.8rem; font-family:DM Mono,monospace;">'
            '○ AI Offline</div>',
            unsafe_allow_html=True
        )

    st.markdown("""
    <div style='background:rgba(0,229,195,0.06); border:1px solid rgba(0,229,195,0.15); 
         border-radius:8px; padding:0.7rem; margin-top:0.5rem;
         font-size:0.72rem; color:#8b9dc3; font-family:DM Mono,monospace;'>
    Get a FREE key at<br>
    <a href='https://aistudio.google.com/app/apikey' target='_blank' 
       style='color:#00e5c3;'>aistudio.google.com</a>
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    # ── File Upload ──────────────────────────────────────────────────────
    st.markdown("**📁 Upload Transactions**")
    st.markdown(
        '<div style="font-size:0.75rem; color:#8b9dc3; font-family:DM Mono,monospace; '
        'margin-bottom:0.5rem;">CSV with: Date, Description, Amount</div>',
        unsafe_allow_html=True
    )

    uploaded_file = st.file_uploader(
        "Upload CSV",
        type=["csv"],
        label_visibility="collapsed",
    )

    # ── Sample CSV download ──────────────────────────────────────────────
    sample_csv = generate_sample_csv()
    st.download_button(
        label="⬇️ Download Sample CSV",
        data=sample_csv,
        file_name="sample_transactions.csv",
        mime="text/csv",
        use_container_width=True,
    )

    if uploaded_file:
        with st.spinner("Processing transactions..."):
            try:
                df = load_and_clean_csv(uploaded_file)

                # AI categorization if Gemini is ready
                if st.session_state.gemini_ready and "Category" not in df.columns:
                    with st.spinner("🤖 Categorizing with AI..."):
                        try:
                            categories = categorize_transactions(df["Description"].tolist())
                            df["Category"] = categories
                        except Exception:
                            df["Category"] = "Others"
                elif "Category" not in df.columns:
                    df["Category"] = "Others"

                summary = generate_summary(df)
                context_str = build_context_string(df, summary)

                st.session_state.df = df
                st.session_state.summary = summary
                st.session_state.context_str = context_str
                st.session_state.overview_shown = False  # trigger new overview

                st.success(f"✅ {len(df)} transactions loaded!")

            except ValueError as e:
                st.error(f"❌ {e}")
            except Exception as e:
                st.error(f"❌ Unexpected error: {e}")

    # ── Clear chat ───────────────────────────────────────────────────────
    st.divider()
    if st.button("🗑️ Clear Chat", use_container_width=True):
        st.session_state.chat_history = []
        st.session_state.overview_shown = False
        st.rerun()

    st.markdown("""
    <div style='font-size:0.68rem; color:#8b9dc3; font-family:DM Mono,monospace; 
         text-align:center; padding-top:1rem; line-height:1.8;'>
    AI Finance Copilot v1.0<br>
    Not financial advice. For informational use only.
    </div>
    """, unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# Main layout
# ══════════════════════════════════════════════════════════════════════════════
st.markdown("""
<div style='padding: 1.5rem 0 1rem;'>
    <div class='copilot-title'>AI Personal Finance Copilot</div>
    <div class='copilot-subtitle'>Intelligent spending analysis · Powered by Gemini</div>
</div>
""", unsafe_allow_html=True)

# ── No data state ────────────────────────────────────────────────────────────
if st.session_state.df is None:
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.markdown("""
        <div style='text-align:center; padding: 4rem 2rem; 
             background: linear-gradient(135deg, rgba(0,229,195,0.04), rgba(124,111,205,0.04));
             border: 1px dashed rgba(0,229,195,0.2); border-radius: 20px; margin-top: 2rem;'>
            <div style='font-size: 3.5rem; margin-bottom: 1rem;'>📊</div>
            <div style='font-family: Syne, sans-serif; font-size: 1.4rem; font-weight: 700;
                 color: #e8eaf6; margin-bottom: 0.5rem;'>Upload Your Transactions</div>
            <div style='font-size: 0.9rem; color: #8b9dc3; line-height: 1.6;'>
                Upload a CSV with <code style="color:#00e5c3;">Date</code>, 
                <code style="color:#00e5c3;">Description</code>, 
                <code style="color:#00e5c3;">Amount</code> columns<br>
                and get AI-powered spending insights instantly.
            </div>
            <div style='margin-top: 1.5rem; font-size: 0.8rem; color: #8b9dc3; 
                 font-family: DM Mono, monospace;'>
                ← Use the sidebar to get started
            </div>
        </div>
        """, unsafe_allow_html=True)
    st.stop()


# ══════════════════════════════════════════════════════════════════════════════
# Data is loaded — show dashboard
# ══════════════════════════════════════════════════════════════════════════════
df = st.session_state.df
summary = st.session_state.summary

# ── KPI Metrics ──────────────────────────────────────────────────────────────
c1, c2, c3, c4 = st.columns(4)

metrics = [
    (c1, "TOTAL SPENDING", f"₹{summary.get('total_spending', 0):,.0f}", summary.get('date_range', '')),
    (c2, "THIS MONTH", f"₹{summary.get('latest_month_total', 0):,.0f}", summary.get('latest_month', '')),
    (c3, "TRANSACTIONS", str(summary.get('num_transactions', 0)), "total recorded"),
    (c4, "EST. SAVINGS", f"₹{summary.get('estimated_savings', 0):,.0f}", "estimated buffer"),
]

for col, label, value, sub in metrics:
    with col:
        st.markdown(f"""
        <div class='metric-card'>
            <div class='metric-label'>{label}</div>
            <div class='metric-value'>{value}</div>
            <div class='metric-sub'>{sub}</div>
        </div>
        """, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ── AI Overview (shown once after upload) ───────────────────────────────────
if st.session_state.gemini_ready and not st.session_state.overview_shown:
    with st.spinner("🤖 Generating your financial overview..."):
        overview = generate_financial_overview(st.session_state.context_str)
        st.session_state.overview_shown = True
        st.markdown(f"""
        <div class='overview-box'>
            <div style='font-family:Syne,sans-serif; font-weight:700; font-size:0.9rem; 
                 color:#00e5c3; margin-bottom:0.75rem;'>
            ✦ AI Financial Health Overview
            </div>
            <div style='font-size:0.88rem; color:#e8eaf6; line-height:1.7;'>
            {markdown.markdown(overview)}
            </div>
        </div>
        """, unsafe_allow_html=True)

# ── Charts ───────────────────────────────────────────────────────────────────
st.markdown("<div class='section-header'>📈 Spending Analytics</div>", unsafe_allow_html=True)

chart_col1, chart_col2 = st.columns(2)

# Plotly theme settings
PLOT_BG = "#111520"
PAPER_BG = "#111520"
FONT_COLOR = "#e8eaf6"
GRID_COLOR = "rgba(255,255,255,0.05)"
TEAL = "#00e5c3"

PALETTE = [
    "#00e5c3", "#7c6fcd", "#f5a623", "#e84393", "#4facfe",
    "#38f9d7", "#a18cd1", "#fbc2eb"
]

with chart_col1:
    # Category donut chart
    if "Category" in df.columns and summary.get("category_breakdown"):
        cat_df = pd.DataFrame(
            list(summary["category_breakdown"].items()),
            columns=["Category", "Amount"]
        )
        fig = px.pie(
            cat_df, names="Category", values="Amount",
            hole=0.55,
            color_discrete_sequence=PALETTE,
        )
        fig.update_traces(
            textposition="outside",
            textinfo="label+percent",
            textfont_size=11,
            marker=dict(line=dict(color=PLOT_BG, width=2)),
        )
        fig.update_layout(
            title=dict(text="Spending by Category", font=dict(family="Syne", size=14, color=FONT_COLOR)),
            paper_bgcolor=PAPER_BG,
            plot_bgcolor=PLOT_BG,
            font=dict(color=FONT_COLOR),
            showlegend=False,
            margin=dict(t=50, b=20, l=20, r=20),
            height=320,
        )
        st.plotly_chart(fig, use_container_width=True)

with chart_col2:
    # Monthly trend bar chart
    if summary.get("monthly_breakdown"):
        months = list(summary["monthly_breakdown"].keys())
        amounts = list(summary["monthly_breakdown"].values())

        fig2 = go.Figure(go.Bar(
            x=months, y=amounts,
            marker=dict(
                color=amounts,
                colorscale=[[0, "#7c6fcd"], [0.5, "#00e5c3"], [1, "#f5a623"]],
                showscale=False,
                line=dict(width=0),
            ),
            text=[f"₹{a:,.0f}" for a in amounts],
            textposition="outside",
            textfont=dict(size=10, color=FONT_COLOR),
        ))
        fig2.update_layout(
            title=dict(text="Monthly Spending Trend", font=dict(family="Syne", size=14, color=FONT_COLOR)),
            paper_bgcolor=PAPER_BG,
            plot_bgcolor=PLOT_BG,
            font=dict(color=FONT_COLOR),
            xaxis=dict(gridcolor=GRID_COLOR, linecolor=GRID_COLOR, tickfont=dict(size=10)),
            yaxis=dict(gridcolor=GRID_COLOR, linecolor=GRID_COLOR, tickprefix="₹"),
            margin=dict(t=50, b=30, l=20, r=20),
            height=320,
        )
        st.plotly_chart(fig2, use_container_width=True)

# ── Chat Interface ────────────────────────────────────────────────────────────
st.markdown("<div class='section-header'>🤖 AI Chat Assistant</div>", unsafe_allow_html=True)

if not st.session_state.gemini_ready:
    st.warning("⚠️ Enter your Gemini API key in the sidebar to enable the AI assistant.")
else:
    # ── Suggestion chips ─────────────────────────────────────────────────
    suggestions = [
        "How much did I spend this month?",
        "Where am I overspending?",
        "Can I afford a ₹20000 purchase?",
        "Give me savings advice",
        "What's my biggest expense category?",
        "Show me my spending trend",
    ]

    # Render as buttons using columns
    chip_cols = st.columns(len(suggestions))
    for i, (col, suggestion) in enumerate(zip(chip_cols, suggestions)):
        with col:
            if st.button(suggestion, key=f"chip_{i}", use_container_width=False):
                st.session_state._pending_message = suggestion

    # ── Chat history display ─────────────────────────────────────────────
    chat_html = '<div class="chat-wrapper" id="chat-box">'

    if not st.session_state.chat_history:
        chat_html += """
        <div style='text-align:center; padding:3rem 1rem; color:#8b9dc3;'>
            <div style='font-size:2rem; margin-bottom:0.75rem;'>💬</div>
            <div style='font-family:Syne,sans-serif; font-size:1rem; color:#e8eaf6;'>
                Ask me anything about your finances</div>
            <div style='font-size:0.8rem; margin-top:0.4rem; font-family:DM Mono,monospace;'>
                Try a suggestion above or type your question below</div>
        </div>
        """
    else:
        for msg in st.session_state.chat_history:
            if msg["role"] == "user":
                chat_html += f"""
                <div class='msg-user'>
                    <div class='bubble-user'>{msg['content']}</div>
                    <div class='avatar avatar-user'>👤</div>
                </div>
                """
            else:
                
                content = markdown.markdown(msg["content"])
                chat_html += f"""
                <div class='msg-ai'>
                    <div class='avatar avatar-ai'>✦</div>
                    <div class='bubble-ai'>{content}</div>
                </div>
                """

    chat_html += "</div>"
    st.markdown(chat_html, unsafe_allow_html=True)

    # ── Input area ───────────────────────────────────────────────────────
    input_col, btn_col = st.columns([5, 1])

    with input_col:
        user_input = st.text_input(
            "Message",
            placeholder="Ask about your spending, savings, affordability...",
            label_visibility="collapsed",
            key="chat_input",
        )

    with btn_col:
        send_clicked = st.button("Send →", use_container_width=True)

    # ── Handle pending (chip) messages ───────────────────────────────────
    pending = st.session_state.pop("_pending_message", None)
    message_to_send = pending or (user_input if send_clicked or (user_input and user_input.endswith("\n")) else None)

    if send_clicked and user_input:
        message_to_send = user_input

    if message_to_send:
        # Add to history
        st.session_state.chat_history.append({
            "role": "user",
            "content": message_to_send,
        })

        with st.spinner("🤖 Thinking..."):
            response = ask_ai(
                user_message=message_to_send,
                context=st.session_state.context_str,
                chat_history=st.session_state.chat_history[:-1],
                summary=st.session_state.summary,
            )

        st.session_state.chat_history.append({
            "role": "assistant",
            "content": response,
        })

        st.rerun()


# ── Transaction Table ─────────────────────────────────────────────────────────
with st.expander("📋 View Transaction Details", expanded=False):
    display_df = df[["Date", "Description", "Amount"] + (["Category"] if "Category" in df.columns else [])].copy()
    display_df["Date"] = display_df["Date"].dt.strftime("%Y-%m-%d")
    display_df["Amount"] = display_df["Amount"].apply(lambda x: f"₹{x:,.2f}")
    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True,
    )

# ── Footer ────────────────────────────────────────────────────────────────────
st.markdown("""
<div style='text-align:center; padding: 2rem 0 1rem; 
     font-family:DM Mono,monospace; font-size:0.7rem; color:#8b9dc3;
     border-top: 1px solid rgba(255,255,255,0.05); margin-top: 2rem;'>
    AI Finance Copilot · Not financial advice · For informational purposes only<br>
    Built with Streamlit + Google Gemini
</div>
""", unsafe_allow_html=True)
