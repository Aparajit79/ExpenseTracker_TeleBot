from bot.storage import (
    load_expenses,
    add_expense,
    delete_expense,
    get_total,
    load_budgets,
    save_budgets,
)
import os
import sys
import streamlit as st
import pandas as pd
from datetime import datetime, date
import plotly.express as px

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))


st.set_page_config(
    page_title="Spendly Dashboard",
    page_icon="💸",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Import Outfit & Inter Google Fonts and Custom Modern Light CSS
st.html("""
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Outfit:wght@500;600;700;800&display=swap" rel="stylesheet">
<style>
/* Global Styling overrides */
.stApp {
    background-color: #090d16 !important;
    color: #f8fafc !important;
    font-family: 'Inter', sans-serif !important;
}

h1, h2, h3, h4, h5, h6 {
    font-family: 'Outfit', sans-serif !important;
    font-weight: 700 !important;
    color: #ffffff !important;
}

/* Metrics Cards */
.metric-card {
    background-color: #131b2e !important;
    border-radius: 16px;
    padding: 24px;
    box-shadow: 0 4px 20px -2px rgba(0, 0, 0, 0.2), 0 2px 8px -1px rgba(0, 0, 0, 0.15);
    border: 1px solid rgba(255, 255, 255, 0.06) !important;
    transition: all 0.25s cubic-bezier(0.4, 0, 0.2, 1);
    margin-bottom: 20px;
    position: relative;
    overflow: hidden;
}
.metric-card:hover {
    transform: translateY(-4px);
    box-shadow: 0 16px 28px -4px rgba(0, 0, 0, 0.45), 0 4px 12px -2px rgba(0, 0, 0, 0.25);
    border-color: rgba(99, 102, 241, 0.5) !important;
}
.metric-card::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    height: 100%;
    width: 4px;
    background: var(--accent, #6366f1);
}
.metric-card.spent::before { --accent: #6366f1; }
.metric-card.people::before { --accent: #10b981; }
.metric-card.tx::before { --accent: #f59e0b; }

.metric-card h3 {
    color: #94a3b8 !important;
    font-size: 0.8rem !important;
    text-transform: uppercase !important;
    letter-spacing: 0.07em !important;
    margin-top: 0 !important;
    margin-bottom: 6px !important;
    font-weight: 600 !important;
}
.metric-card h2 {
    color: #ffffff !important;
    font-size: 1.85rem !important;
    margin: 0 !important;
    font-weight: 800 !important;
    font-family: 'Outfit', sans-serif !important;
}

/* Budget Alerts styling */
.budget-alert {
    background-color: #2e1018 !important;
    border: 1px solid #5c1d24 !important;
    border-radius: 14px;
    padding: 16px 20px;
    color: #fda4af !important;
    margin-bottom: 20px;
    display: flex;
    align-items: center;
    box-shadow: 0 4px 12px rgba(225, 29, 72, 0.08);
    font-family: 'Inter', sans-serif;
}
.progress-bar-bg {
    background-color: #4c151e !important;
    border-radius: 999px;
    height: 6px;
    width: 100%;
    margin-top: 8px;
    overflow: hidden;
}
.progress-bar-fill {
    background: linear-gradient(90deg, #f43f5e, #e11d48) !important;
    height: 100%;
    border-radius: 999px;
}

/* Sidebar Overrides */
section[data-testid="stSidebar"] {
    background-color: #131b2e !important;
    border-right: 1px solid rgba(255, 255, 255, 0.06);
}
section[data-testid="stSidebar"] h2 {
    font-size: 1.25rem !important;
    font-weight: 700 !important;
    color: #ffffff !important;
    margin-bottom: 12px !important;
}

/* Buttons */
.stButton>button {
    background: linear-gradient(135deg, #6366f1 0%, #4f46e5 100%) !important;
    color: white !important;
    border: none !important;
    border-radius: 10px !important;
    padding: 8px 16px !important;
    font-weight: 600 !important;
    transition: all 0.2s ease !important;
    box-shadow: 0 4px 10px rgba(99, 102, 241, 0.3) !important;
    font-family: 'Inter', sans-serif !important;
}
.stButton>button:hover {
    transform: translateY(-1px) !important;
    box-shadow: 0 6px 14px rgba(99, 102, 241, 0.45) !important;
    color: white !important;
    border: none !important;
}
.stButton>button:active {
    transform: translateY(1px) !important;
}

/* Hide default Streamlit footer & header for cleaner look */
header { visibility: hidden; }
footer { visibility: hidden; }
</style>
""")


def get_dataframe():
    expenses = load_expenses()
    if not expenses:
        return pd.DataFrame(columns=["id", "date", "person", "category", "amount", "description"])
    return pd.DataFrame(expenses)


df = get_dataframe()
budgets = load_budgets()


global_category_totals = df.groupby(
    "category")["amount"].sum().to_dict() if not df.empty else {}

# Header
st.html("""
<div style='margin-bottom: 25px;'>
    <h1 style='font-size: 2.5rem; margin-bottom: 5px; font-weight: 800; font-family: "Outfit", sans-serif; color: #ffffff;'>💸 Spendly Expense Tracker</h1>
    <p style='color: #94a3b8; font-size: 1.05rem; margin: 0;'>Track and analyze personal expenses in real-time supported by Telegram bot</p>
</div>
""")

# Create Tabs
tab_dashboard, tab_add, tab_budget = st.tabs(
    ["📊 Spending Analytics", "➕ Log New Expense", "🎯 Set Budgets"])

with tab_dashboard:

    for cat, limit in budgets.items():
        if limit and limit > 0:
            spent = global_category_totals.get(cat, 0)
            if spent > limit:
                pct = int((spent / limit) * 100)
                over = spent - limit
                st.html(f"""
<div class="budget-alert">
    <div style="flex-grow: 1;">
        <strong>⚠️ {cat} budget exceeded</strong>
        <div style="font-size: 0.85rem; margin-top: 4px;">{pct}% of budget used — over by ₹{over:.2f}</div>
        <div class="progress-bar-bg">
            <div class="progress-bar-fill" style="width: 100%;"></div>
        </div>
    </div>
    <div style="font-weight: bold; margin-left: 15px;">₹{spent:.2f} / ₹{limit:.2f}</div>
</div>
""")

    # 2. Filters
    filtered_df = df.copy()
    if not df.empty:
        st.html("<div style='margin-top: 10px; margin-bottom: 5px; font-weight: 600; color: #cbd5e1;'>🔍 Filter expenses</div>")
        f_col1, f_col2 = st.columns(2)
        with f_col1:
            person_options = ["Everyone"] + \
                sorted(df["person"].unique().tolist())
            selected_person = st.pills(
                "Person", person_options, default="Everyone", label_visibility="collapsed")
        with f_col2:
            category_options = ["All Categories"] + \
                sorted(df["category"].unique().tolist())
            selected_category = st.pills(
                "Category", category_options, default="All Categories", label_visibility="collapsed")

        # Handle deselect fallback
        if not selected_person:
            selected_person = "Everyone"
        if not selected_category:
            selected_category = "All Categories"

        if selected_person != "Everyone":
            filtered_df = filtered_df[filtered_df["person"] == selected_person]
        if selected_category != "All Categories":
            filtered_df = filtered_df[filtered_df["category"]
                                      == selected_category]

    st.html("<div style='margin-top: 15px;'></div>")

    # Metrics
    col1, col2, col3 = st.columns(3)
    total_amount = filtered_df["amount"].sum(
    ) if not filtered_df.empty else 0.0
    total_tx = len(filtered_df)
    people_count = filtered_df["person"].nunique(
    ) if not filtered_df.empty else 0

    col1.html(
        f'<div class="metric-card spent"><h3>Total Spent</h3><h2>₹{total_amount:,.2f}</h2></div>')
    col2.html(
        f'<div class="metric-card people"><h3>People</h3><h2>{people_count}</h2></div>')
    col3.html(
        f'<div class="metric-card tx"><h3>Transactions</h3><h2>{total_tx}</h2></div>')

    # Charts
    if not df.empty:
        if not filtered_df.empty:
            chart_col1, chart_col2 = st.columns([2, 1])

            # Custom colors
            color_map = {
                "Food": "#6366f1",
                "Rent": "#f43f5e",
                "Transport": "#06b6d4",
                "Shopping": "#10b981",
                "Bills": "#eab308",
                "Entertainment": "#ec4899",
                "Health": "#8b5cf6",
                "Travel": "#3b82f6",
                "Other": "#94a3b8"
            }

            with chart_col1:
                st.markdown("### Spending trend")
                trend_df = filtered_df.groupby(
                    "date")["amount"].sum().reset_index()
                trend_df = trend_df.sort_values("date")
                fig_trend = px.area(trend_df, x="date", y="amount")
                fig_trend.update_traces(
                    line=dict(shape="spline", width=3.5, color="#6366f1"),
                    fill="tozeroy",
                    fillcolor="rgba(99, 102, 241, 0.12)",
                    hovertemplate="📅 <b>%{x}</b><br>💵 Total Spent: <b>₹%{y:,.2f}</b><extra></extra>"
                )
                fig_trend.update_layout(
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    margin=dict(t=10, b=10, l=0, r=0),
                    xaxis=dict(
                        showgrid=False,
                        linecolor="rgba(0,0,0,0)",
                        tickfont=dict(family="Inter, sans-serif",
                                      size=11, color="#94a3b8")
                    ),
                    yaxis=dict(
                        showgrid=True,
                        gridcolor="rgba(255, 255, 255, 0.08)",
                        gridwidth=1,
                        tickprefix="₹",
                        tickfont=dict(family="Inter, sans-serif",
                                      size=11, color="#94a3b8"),
                        linecolor="rgba(0,0,0,0)"
                    ),
                    hoverlabel=dict(
                        bgcolor="#1e293b",
                        font_size=13,
                        font_family="Inter, sans-serif",
                        font_color="#ffffff"
                    )
                )
                st.plotly_chart(fig_trend, use_container_width=True)

            with chart_col2:
                st.markdown("### By category")
                filtered_category_totals = filtered_df.groupby(
                    "category")["amount"].sum().to_dict()
                cat_df = pd.DataFrame(list(filtered_category_totals.items()), columns=[
                                      "Category", "Amount"])
                fig_cat = px.pie(cat_df, values="Amount", names="Category",
                                 hole=0.62, color="Category", color_discrete_map=color_map)
                fig_cat.update_traces(
                    hovertemplate="📁 <b>%{label}</b><br>💵 Amount: <b>₹%{value:,.2f}</b><br>📊 Share: <b>%{percent}</b><extra></extra>",
                    textinfo="percent",
                    textfont_size=11,
                    textfont_family="Inter, sans-serif",
                    textposition="inside"
                )
                fig_cat.update_layout(
                    showlegend=False,
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    margin=dict(t=10, b=10, l=0, r=0),
                    hoverlabel=dict(
                        bgcolor="#1e293b",
                        font_size=13,
                        font_family="Inter, sans-serif",
                        font_color="#ffffff"
                    )
                )
                fig_cat.add_annotation(
                    text=f"<span style='font-size:0.8rem;color:#94a3b8;font-family:Inter,sans-serif;font-weight:500;'>Total Spent</span><br><span style='font-size:1.25rem;font-weight:800;color:#ffffff;font-family:Outfit,sans-serif;'>₹{total_amount:,.0f}</span>",
                    x=0.5, y=0.5,
                    showarrow=False
                )
                st.plotly_chart(fig_cat, use_container_width=True)

            st.markdown("---")

            st.markdown("### Spending by person")
            person_df = filtered_df.groupby(
                "person")["amount"].sum().reset_index()
            person_df = person_df.sort_values("amount", ascending=True)
            fig_person = px.bar(
                person_df,
                y="person",
                x="amount",
                orientation="h",
                color="person",
                color_discrete_sequence=[
                    "#6366f1", "#10b981", "#f43f5e", "#06b6d4", "#eab308"]
            )
            fig_person.update_traces(
                texttemplate="<b>₹%{x:,.2f}</b>",
                textposition="outside",
                hovertemplate="👤 <b>%{y}</b><br>💵 Total Spent: <b>₹%{x:,.2f}</b><extra></extra>",
                textfont=dict(family="Inter, sans-serif",
                              size=11, color="#ffffff"),
                cliponaxis=False
            )
            fig_person.update_layout(
                showlegend=False,
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                margin=dict(t=20, b=10, l=0, r=0),
                xaxis=dict(
                    showgrid=True,
                    gridcolor="rgba(255, 255, 255, 0.08)",
                    tickprefix="₹",
                    tickfont=dict(family="Inter, sans-serif",
                                  size=11, color="#94a3b8"),
                    title=None
                ),
                yaxis=dict(
                    showgrid=False,
                    tickfont=dict(family="Inter, sans-serif",
                                  size=12, color="#f8fafc"),
                    title=None
                ),
                hoverlabel=dict(
                    bgcolor="#1e293b",
                    font_size=13,
                    font_family="Inter, sans-serif",
                    font_color="#ffffff"
                )
            )
            st.plotly_chart(fig_person, use_container_width=True)

            st.markdown("---")

            st.markdown("### Recent Transactions")

            category_visuals = {
                "Food": {"emoji": "🍔", "bg": "rgba(99, 102, 241, 0.15)"},
                "Rent": {"emoji": "🏠", "bg": "rgba(244, 63, 94, 0.15)"},
                "Transport": {"emoji": "🚗", "bg": "rgba(6, 182, 212, 0.15)"},
                "Shopping": {"emoji": "🛍️", "bg": "rgba(16, 185, 129, 0.15)"},
                "Bills": {"emoji": "🧾", "bg": "rgba(234, 179, 8, 0.15)"},
                "Entertainment": {"emoji": "🍿", "bg": "rgba(236, 72, 153, 0.15)"},
                "Health": {"emoji": "🏥", "bg": "rgba(139, 92, 246, 0.15)"},
                "Travel": {"emoji": "✈️", "bg": "rgba(59, 130, 246, 0.15)"},
                "Other": {"emoji": "⚙️", "bg": "rgba(148, 163, 184, 0.15)"}
            }

            # Streamlit layout for custom list
            for idx, row in filtered_df.sort_values("date", ascending=False).iterrows():
                t_col1, t_col2, t_col3, t_col4 = st.columns([1, 6, 2, 1])
                vis = category_visuals.get(
                    row['category'], category_visuals["Other"])
                t_col1.html(
                    f"<div style='width: 46px; height: 46px; border-radius: 12px; background-color: {vis['bg']}; display: flex; align-items: center; justify-content: center; font-size: 1.35rem;'>{vis['emoji']}</div>")
                t_col2.html(
                    f"<div style='font-family: Inter, sans-serif;'><strong style='color: #f8fafc; font-size: 0.95rem;'>{row['description'] or row['category']}</strong><br><span style='color: #94a3b8; font-size: 0.8rem;'>{row['person']} • {row['category']} • {row['date']}</span></div>")
                t_col3.html(
                    f"<div style='font-family: Outfit, sans-serif; font-weight: 700; font-size: 1.15rem; color: #ffffff; text-align: right; margin-top: 8px;'>₹{row['amount']:.2f}</div>")
                with t_col4:
                    if st.button("🗑️", key=f"del_{row['id']}", help="Delete expense"):
                        delete_expense(row['id'])
                        st.rerun()
                st.html(
                    "<hr style='margin: 8px 0; border-color: rgba(255,255,255,0.08);'>")
        else:
            st.info("No expenses match the selected filters.")

    else:
        st.info("No expenses found. Add some using the Log New Expense tab!")

with tab_add:
    st.html("<h2 style='margin-top: 10px;'>➕ Log a New Expense</h2>")
    st.markdown(
        "Fill out the form below to register a new transaction in the database.")
    col_add_form, _ = st.columns([2, 1])
    with col_add_form:
        with st.form("add_expense_form", clear_on_submit=True):
            e_date = st.date_input("Date", value=date.today())
            e_person = st.text_input("Person")
            e_cat = st.selectbox("Category", [
                                 "Food", "Rent", "Transport", "Shopping", "Bills", "Entertainment", "Health", "Travel", "Other"])
            e_amt = st.number_input("Amount (₹)", min_value=0.01, step=10.0)
            e_desc = st.text_input("Description")
            if st.form_submit_button("Add Expense", use_container_width=True):
                if e_person:
                    add_expense(e_date.isoformat(), e_person,
                                e_cat, e_amt, e_desc)
                    st.success("Expense added successfully!")
                    st.rerun()
                else:
                    st.error("Person name is required.")

with tab_budget:
    st.html("<h2 style='margin-top: 10px;'>🎯 Set Category Budgets</h2>")
    st.markdown(
        "Define spending limits per category. Alerts will trigger if expenses exceed these amounts.")
    col_budget_form, _ = st.columns([2, 1])
    with col_budget_form:
        with st.form("budget_form"):
            categories = ["Food", "Rent", "Transport", "Shopping",
                          "Bills", "Entertainment", "Health", "Travel", "Other"]
            new_budgets = {}
            for cat in categories:
                current_limit = budgets.get(cat, 0.0)
                spent = global_category_totals.get(cat, 0)
                st.write(f"**{cat}** (Spent: ₹{spent:.2f})")
                val = st.number_input(f"Limit for {cat} (₹)", min_value=0.0, value=float(
                    current_limit), step=100.0, key=f"bdgt_{cat}")
                new_budgets[cat] = val
                st.markdown("---")

            if st.form_submit_button("Save Budgets", use_container_width=True):
                save_budgets(new_budgets)
                st.success("Budgets saved successfully!")
                st.rerun()
