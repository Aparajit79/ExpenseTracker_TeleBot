
import os
import sys
import json
import streamlit as st
import pandas as pd
from datetime import datetime, date


sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from bot.storage import (
    load_expenses,
    add_expense,
    delete_expense,
    get_total,
    get_total_by_person,
    get_total_by_category,
)



st.set_page_config(
    page_title="💸 Expense Tracker",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    /* Main background */
    .stApp {
        background: linear-gradient(135deg, #0f0c29, #302b63, #24243e);
    }

    /* Cards */
    .metric-card {
        background: rgba(255, 255, 255, 0.08);
        backdrop-filter: blur(10px);
        border-radius: 16px;
        padding: 24px;
        text-align: center;
        border: 1px solid rgba(255, 255, 255, 0.15);
        margin-bottom: 16px;
    }
    .metric-card h2 {
        color: #a78bfa;
        font-size: 2.2rem;
        margin: 0;
    }
    .metric-card p {
        color: #94a3b8;
        font-size: 0.95rem;
        margin: 8px 0 0 0;
    }

    /* Section headers */
    .section-header {
        color: #e2e8f0;
        font-size: 1.5rem;
        font-weight: 600;
        margin: 32px 0 16px 0;
        padding-bottom: 8px;
        border-bottom: 2px solid rgba(167, 139, 250, 0.3);
    }

    /* Success message */
    .success-box {
        background: rgba(34, 197, 94, 0.15);
        border: 1px solid rgba(34, 197, 94, 0.3);
        border-radius: 12px;
        padding: 16px;
        color: #4ade80;
        text-align: center;
        font-weight: 500;
    }
    </style>
    """,
    unsafe_allow_html=True,
)



def get_dataframe():
    """Load expenses and convert to a Pandas DataFrame."""
    expenses = load_expenses()
    if not expenses:
        return pd.DataFrame(columns=["id", "date", "person", "category", "amount", "description"])
    df = pd.DataFrame(expenses)
    return df




st.sidebar.markdown("## ➕ Add New Expense")

with st.sidebar.form("add_expense_form", clear_on_submit=True):
   
    expense_date = st.date_input("📅 Date", value=date.today())

    expense_person = st.text_input("👤 Person", placeholder="e.g. jhon")


    expense_category = st.selectbox(
        "📂 Category",
        ["Food", "Rent", "Transport", "Shopping", "Bills", "Entertainment", "Other"],
    )

    # Amount
    expense_amount = st.number_input("💵 Amount (₹)", min_value=0.01, step=0.50, format="%.2f")

    # Description
    expense_desc = st.text_input("📝 Description", placeholder="e.g. Lunch at cafe")

    # Submit button
    submitted = st.form_submit_button("✅ Add Expense", use_container_width=True)

    if submitted:
        if not expense_person.strip():
            st.sidebar.error("❌ Person name is required!")
        elif expense_amount <= 0:
            st.sidebar.error("❌ Amount must be greater than zero!")
        else:
            add_expense(
                date=expense_date.isoformat(),
                person=expense_person.strip(),
                category=expense_category,
                amount=expense_amount,
                description=expense_desc.strip(),
            )
            st.sidebar.success(f"✅ ₹{expense_amount:.2f} expense added for {expense_person}!")
            st.rerun()




st.markdown(
    "<h1 style='text-align:center; color:#e2e8f0;'>💸 Personal Expense Tracker</h1>"
    "<p style='text-align:center; color:#94a3b8;'>Track expenses via Telegram Bot or this Dashboard</p>",
    unsafe_allow_html=True,
)

df = get_dataframe()


col1, col2, col3 = st.columns(3)

total_amount = get_total()
total_count = len(df)
person_totals = get_total_by_person()
top_spender = max(person_totals, key=person_totals.get) if person_totals else "N/A"

with col1:
    st.markdown(
        f'<div class="metric-card"><h2>₹{total_amount:.2f}</h2><p>Total Spent</p></div>',
        unsafe_allow_html=True,
    )

with col2:
    st.markdown(
        f'<div class="metric-card"><h2>{total_count}</h2><p>Total Expenses</p></div>',
        unsafe_allow_html=True,
    )

with col3:
    st.markdown(
        f'<div class="metric-card"><h2>{top_spender}</h2><p>Top Spender</p></div>',
        unsafe_allow_html=True,
    )

st.markdown("---")

# --- Charts Section ---
if not df.empty:
    chart_col1, chart_col2 = st.columns(2)

    with chart_col1:
        st.markdown('<div class="section-header">📊 Spending by Category</div>', unsafe_allow_html=True)
        category_totals = get_total_by_category()
        cat_df = pd.DataFrame(
            list(category_totals.items()), columns=["Category", "Amount"]
        )
        st.bar_chart(cat_df.set_index("Category"))

    with chart_col2:
        st.markdown('<div class="section-header">👥 Spending by Person</div>', unsafe_allow_html=True)
        person_df = pd.DataFrame(
            list(person_totals.items()), columns=["Person", "Amount"]
        )
        st.bar_chart(person_df.set_index("Person"))

    st.markdown("---")

    # --- Expenses Table ---
    st.markdown('<div class="section-header">📋 All Expenses</div>', unsafe_allow_html=True)

    # Filter options
    filter_col1, filter_col2 = st.columns(2)
    with filter_col1:
        persons = ["All"] + sorted(df["person"].unique().tolist())
        selected_person = st.selectbox("Filter by Person", persons)
    with filter_col2:
        categories = ["All"] + sorted(df["category"].unique().tolist())
        selected_category = st.selectbox("Filter by Category", categories)

    # Apply filters
    filtered_df = df.copy()
    if selected_person != "All":
        filtered_df = filtered_df[filtered_df["person"] == selected_person]
    if selected_category != "All":
        filtered_df = filtered_df[filtered_df["category"] == selected_category]

    # Display the table (newest first)
    display_df = filtered_df.sort_values("date", ascending=False).reset_index(drop=True)
    display_df.index = display_df.index + 1  # Start numbering from 1
    st.dataframe(
        display_df[["date", "person", "category", "amount", "description"]],
        use_container_width=True,
        height=400,
    )

    # Show filtered total
    filtered_total = filtered_df["amount"].sum()
    st.markdown(
        f'<div class="success-box">Filtered Total: ₹{filtered_total:.2f} ({len(filtered_df)} expenses)</div>',
        unsafe_allow_html=True,
    )

else:
    st.info("📂 No expenses logged yet! Use the sidebar form or the Telegram Bot to add your first expense.")


st.markdown("---")
st.markdown(
    "<p style='text-align:center; color:#64748b; font-size:0.85rem;'>"
    "Built with ❤️ using Python, Streamlit & Telegram Bot"
    "</p>",
    unsafe_allow_html=True,
)
