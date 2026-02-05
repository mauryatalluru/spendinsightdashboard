"""
Spend Insight Mini Dashboard
A lightweight prototype to explore basic spend visibility tools.
"""

import streamlit as st
import pandas as pd

# =============================================================================
# PAGE CONFIGURATION
# =============================================================================
st.set_page_config(
    page_title="Spend Insight Mini Dashboard",
    page_icon="📊",
    layout="wide",
)

# =============================================================================
# INITIALIZE SESSION STATE - Store expenses in memory across reruns
# =============================================================================
if "expenses" not in st.session_state:
    st.session_state.expenses = pd.DataFrame(
        columns=["Category", "Vendor", "Amount"]
    )

# =============================================================================
# HEADER
# =============================================================================
st.title("Spend Insight Mini Dashboard")
st.caption("A simple prototype to explore spend visibility")

st.divider()

# =============================================================================
# SECTION 1: ADD EXPENSE
# =============================================================================
st.header("📝 Add Expense")

# Create a form for adding expenses (keeps inputs grouped)
with st.form("add_expense_form"):
    # Category dropdown
    category = st.selectbox(
        "Category",
        options=["Software", "Travel", "Hardware", "Marketing", "Other"],
        help="Select the expense category",
    )

    # Vendor text input
    vendor = st.text_input(
        "Vendor",
        placeholder="Enter vendor name",
        help="The vendor or supplier for this expense",
    )

    # Amount number input (value must be >= min_value)
    amount = st.number_input(
        "Amount ($)",
        min_value=0.01,
        value=0.01,
        step=1.0,
        format="%.2f",
        help="Expense amount in dollars",
    )

    submitted = st.form_submit_button("Add Expense")

if submitted:
    if vendor.strip():
        # Add new row to the expenses DataFrame
        new_expense = pd.DataFrame(
            [[category, vendor.strip(), amount]],
            columns=["Category", "Vendor", "Amount"],
        )
        st.session_state.expenses = pd.concat(
            [st.session_state.expenses, new_expense],
            ignore_index=True,
        )
        st.success(f"Added ${amount:,.2f} for {vendor} ({category})")
    else:
        st.warning("Please enter a vendor name.")

st.divider()

# =============================================================================
# SECTION 2: EXPENSE TABLE
# =============================================================================
st.header("📋 Expense Table")

if st.session_state.expenses.empty:
    st.info("No expenses added yet. Add an expense above to get started.")
else:
    # Display the full expense table
    st.dataframe(
        st.session_state.expenses,
        use_container_width=True,
        hide_index=True,
    )

st.divider()

# =============================================================================
# SECTION 3: SPEND BY CATEGORY
# =============================================================================
st.header("📊 Spend by Category")

if st.session_state.expenses.empty:
    st.info("Add expenses to see spend by category.")
else:
    # Group by Category and sum the Amount
    spend_by_category = (
        st.session_state.expenses.groupby("Category")["Amount"]
        .sum()
        .sort_values(ascending=False)
    )

    # Display bar chart (Streamlit built-in)
    chart_data = spend_by_category.to_frame(name="Total Spend ($)")
    st.bar_chart(chart_data)

    # Summary table
    st.subheader("Summary")
    summary_df = spend_by_category.reset_index()
    summary_df.columns = ["Category", "Total Spend ($)"]
    summary_df["Total Spend ($)"] = summary_df["Total Spend ($)"].apply(
        lambda x: f"${x:,.2f}"
    )
    st.dataframe(summary_df, use_container_width=True, hide_index=True)

st.divider()

# =============================================================================
# SECTION 4: TOP VENDORS
# =============================================================================
st.header("🏢 Top Vendors")

if st.session_state.expenses.empty:
    st.info("Add expenses to see top vendors.")
else:
    # Group by Vendor, sum Amount, take top 3
    top_vendors = (
        st.session_state.expenses.groupby("Vendor")["Amount"]
        .sum()
        .sort_values(ascending=False)
        .head(3)
    )

    chart_data = top_vendors.to_frame(name="Total Spend ($)")
    st.bar_chart(chart_data)

st.divider()

# =============================================================================
# SECTION 5: SIMPLE INSIGHTS
# =============================================================================
st.header("💡 Simple Insights")

if st.session_state.expenses.empty:
    st.info("Add expenses to see insights.")
else:
    # Highest category (by total spend in that category)
    spend_by_category = (
        st.session_state.expenses.groupby("Category")["Amount"].sum()
    )
    highest_category = spend_by_category.idxmax()
    highest_category_amount = spend_by_category.max()

    # Largest single expense (one row, no adding up)
    largest_expense = st.session_state.expenses.loc[
        st.session_state.expenses["Amount"].idxmax()
    ]

    col1, col2 = st.columns(2)
    with col1:
        st.metric(
            label="Highest spending category",
            value=f"{highest_category} (${highest_category_amount:,.2f})",
        )
    with col2:
        st.metric(
            label="Largest single expense",
            value=f"${largest_expense['Amount']:,.2f} — {largest_expense['Vendor']}",
        )
