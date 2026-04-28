"""
utils.py — Data processing utilities for AI Personal Finance Copilot
Handles CSV loading, cleaning, and generating financial summaries.
"""

import pandas as pd
import io


def load_and_clean_csv(uploaded_file) -> pd.DataFrame:
    """
    Load a CSV file and clean/normalize the data.
    Expected columns: Date, Description, Amount
    Returns a cleaned DataFrame with additional derived columns.
    """
    try:
        df = pd.read_csv(uploaded_file)
    except Exception as e:
        raise ValueError(f"Could not read CSV file: {e}")

    # Normalize column names (strip whitespace, title-case)
    df.columns = df.columns.str.strip().str.title()

    # Validate required columns
    required = {"Date", "Description", "Amount"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(
            f"CSV is missing required columns: {missing}. "
            f"Found columns: {list(df.columns)}"
        )

    # Drop rows where all required fields are NaN
    df = df.dropna(subset=["Date", "Description", "Amount"])

    # Convert Date to datetime
    df["Date"] = pd.to_datetime(df["Date"], dayfirst=True, errors="coerce")
    df = df.dropna(subset=["Date"])  # drop unparseable dates

    # Convert Amount to numeric (handle currency symbols, commas)
    df["Amount"] = (
        df["Amount"]
        .astype(str)
        .str.replace(r"[₹$€£,\s]", "", regex=True)
        .str.strip()
    )
    df["Amount"] = pd.to_numeric(df["Amount"], errors="coerce")
    df = df.dropna(subset=["Amount"])

    # Keep only expenses (positive amounts); treat negatives as expenses too
    df["Amount"] = df["Amount"].abs()

    # Derive month label
    df["Month"] = df["Date"].dt.to_period("M").astype(str)

    # Sort by date
    df = df.sort_values("Date").reset_index(drop=True)

    return df


def generate_summary(df: pd.DataFrame) -> dict:
    """
    Generate key financial metrics from the cleaned DataFrame.
    Returns a summary dict with totals, per-month, per-category breakdowns.
    """
    if df.empty:
        return {}

    total_spending = df["Amount"].sum()
    avg_transaction = df["Amount"].mean()
    num_transactions = len(df)

    # Monthly breakdown
    monthly = (
        df.groupby("Month")["Amount"]
        .sum()
        .reset_index()
        .rename(columns={"Amount": "Total"})
    )
    monthly_dict = monthly.set_index("Month")["Total"].to_dict()

    # Latest month stats
    latest_month = monthly["Month"].iloc[-1] if not monthly.empty else "N/A"
    latest_month_total = monthly_dict.get(latest_month, 0)

    # Category breakdown (if Category column exists)
    category_dict = {}
    if "Category" in df.columns:
        category_dict = (
            df.groupby("Category")["Amount"]
            .sum()
            .sort_values(ascending=False)
            .to_dict()
        )

    # Top 5 largest transactions
    top_transactions = (
        df.nlargest(5, "Amount")[["Date", "Description", "Amount"]]
        .to_dict(orient="records")
    )

    # Estimated savings proxy: assume income is 20% above spending (no income data)
    estimated_income = total_spending * 1.20
    estimated_savings = estimated_income - total_spending

    return {
        "total_spending": round(total_spending, 2),
        "avg_transaction": round(avg_transaction, 2),
        "num_transactions": num_transactions,
        "monthly_breakdown": monthly_dict,
        "latest_month": latest_month,
        "latest_month_total": round(latest_month_total, 2),
        "category_breakdown": category_dict,
        "top_transactions": top_transactions,
        "estimated_savings": round(estimated_savings, 2),
        "date_range": f"{df['Date'].min().date()} to {df['Date'].max().date()}",
    }


def build_context_string(df: pd.DataFrame, summary: dict) -> str:
    """
    Build a rich text context string from the data to inject into AI prompts.
    """
    if df.empty or not summary:
        return "No financial data available."

    lines = [
        "=== TRANSACTION SUMMARY ===",
        f"Date Range: {summary.get('date_range', 'N/A')}",
        f"Total Transactions: {summary.get('num_transactions', 0)}",
        f"Total Spending: ₹{summary.get('total_spending', 0):,.2f}",
        f"Average Transaction: ₹{summary.get('avg_transaction', 0):,.2f}",
        f"Estimated Savings (buffer): ₹{summary.get('estimated_savings', 0):,.2f}",
        "",
        "=== MONTHLY SPENDING ===",
    ]

    for month, total in summary.get("monthly_breakdown", {}).items():
        lines.append(f"  {month}: ₹{total:,.2f}")

    if summary.get("category_breakdown"):
        lines.append("")
        lines.append("=== CATEGORY BREAKDOWN ===")
        for cat, amt in summary["category_breakdown"].items():
            lines.append(f"  {cat}: ₹{amt:,.2f}")

    lines.append("")
    lines.append("=== TOP 5 TRANSACTIONS ===")
    for t in summary.get("top_transactions", []):
        lines.append(
            f"  {str(t['Date'])[:10]} | {t['Description']} | ₹{t['Amount']:,.2f}"
        )

    return "\n".join(lines)


def generate_sample_csv() -> str:
    """Return a sample CSV string so users can try the app immediately."""
    data = """Date,Description,Amount
2024-01-05,Swiggy Food Order,450
2024-01-08,Amazon Shopping,1200
2024-01-10,Electricity Bill,1800
2024-01-12,Uber Ride,320
2024-01-15,Grocery Store,2100
2024-01-18,Netflix Subscription,649
2024-01-20,Zomato Dinner,780
2024-01-22,Medical Pharmacy,560
2024-01-25,Flight Booking,8500
2024-01-28,Coffee Shop,220
2024-02-02,Swiggy Food Order,380
2024-02-05,Reliance Digital,3200
2024-02-08,Internet Bill,999
2024-02-10,Ola Auto,180
2024-02-12,BookMyShow Movie,600
2024-02-15,Grocery Store,1950
2024-02-18,Clothing Store,2800
2024-02-20,Restaurant Dinner,1100
2024-02-22,Gym Membership,1500
2024-02-25,Petrol Station,2400
2024-03-01,Swiggy Food Order,520
2024-03-05,Amazon Shopping,4500
2024-03-08,Mobile Recharge,399
2024-03-10,Taxi Ride,450
2024-03-12,Cafe Coffee Day,340
2024-03-15,Grocery Store,2300
2024-03-18,Hotel Stay,5500
2024-03-20,Online Course,1999
2024-03-22,Electricity Bill,1650
2024-03-25,Salon Visit,800"""
    return data
