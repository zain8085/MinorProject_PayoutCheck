#app.py

import streamlit as st
import pandas as pd
from auditor import (
    analyze_inventory_variance,
    evaluate_detection,
    generate_sample_datasets,
    parse_unstructured_vendor_bill,
    reconcile_payouts,
)

st.set_page_config(
    page_title="PayoutCheck | Payout Reconciliation and Margin Leakage Detection",
    page_icon=None,
    layout="wide",
)

# 1. Self-Explanatory Header & Architecture Banner for Examiners
st.title("PayoutCheck: Payout Reconciliation and Margin Leakage Detection for Cloud Kitchens and Small Restaurants")
st.markdown(
    "**Automated Financial Reconciliation & Inventory Variance System** - Built to detect hidden revenue leakages "
    "between Kitchen POS billing systems, Food Aggregator (Swiggy/Zomato) weekly settlements, and raw material purchases."
)

with st.expander("How PayoutCheck Works (System Architecture & Audit Rules - Click to View)", expanded=False):
    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown("### Step 1: Data Ingestion")
        st.write(
            "Ingests three data sources: **(1) Kitchen POS Orders** (what was cooked), "
            "**(2) Aggregator Payout CSV** (what Swiggy/Zomato settled), and **(3) Recipe BOM & Vendor Bills**."
        )
    with c2:
        st.markdown("### Step 2: 4-Rule Audit Engine")
        st.write(
            "Executes deterministic `Order_ID` relational joins to flag: **Unpaid Cooked Orders**, "
            "**Silent Commission Overcharges (+18% GST)**, **Missing Packaging Fees**, and **Unverified Penalties**."
        )
    with c3:
        st.markdown("### Step 3: Recovery & Stock Control")
        st.write(
            "Generates a ready-to-submit **Aggregator Dispute CSV** for platform support tickets and flags "
            "**Kitchen Stock Wastage/Pilferage** by comparing theoretical recipe usage against vendor invoices."
        )

def read_table(uploaded):
    """Read an uploaded CSV or Excel file into a DataFrame."""
    if uploaded.name.lower().endswith(".xlsx"):
        return pd.read_excel(uploaded)
    return pd.read_csv(uploaded)


# Load baseline sample datasets for templates and default simulation
sample_pos, sample_agg, default_recipes, default_purchases = generate_sample_datasets()

# 2. Interactive Sidebar with Downloadable CSV Templates
with st.sidebar:
    st.header("Audit Control Panel")
    data_mode = st.radio(
        "1. Choose Data Mode:",
        [
            "Demo Mode: Raju's Biryani Kitchen (120 Orders)",
            "Custom Mode: Upload Your Own CSV or Excel Files",
        ],
    )
    contracted_comm = st.slider(
        "2. Contracted Platform Commission (%):",
        min_value=15.0,
        max_value=30.0,
        value=22.0,
        step=0.5,
        help="Adjust this slider to simulate how changing contracted commission rates impacts overcharge detection.",
    )

    st.divider()
    st.markdown("**Download Sample CSVs to Test Custom Upload:**")
    st.download_button(
        "Download Sample POS CSV",
        data=sample_pos.to_csv(index=False).encode("utf-8"),
        file_name="sample_pos_orders.csv",
        mime="text/csv",
    )
    st.download_button(
        "Download Sample Aggregator CSV",
        data=sample_agg.to_csv(index=False).encode("utf-8"),
        file_name="sample_aggregator_payouts.csv",
        mime="text/csv",
    )

    pos_file = None
    agg_file = None
    if data_mode.startswith("Custom Mode"):
        st.divider()
        pos_file = st.file_uploader("Upload Kitchen POS Report (.csv or .xlsx)", type=["csv", "xlsx"])
        agg_file = st.file_uploader("Upload Aggregator Settlement (.csv or .xlsx)", type=["csv", "xlsx"])

if data_mode.startswith("Demo Mode"):
    pos_df, agg_df = sample_pos, sample_agg
else:
    if pos_file and agg_file:
        pos_df = read_table(pos_file)
        agg_df = read_table(agg_file)
    else:
        st.info("Download the two sample CSV templates from the sidebar (or use your own .csv/.xlsx files with the same column names) and upload both files to run a custom audit.")
        st.stop()

# Maintain editable recipe & purchase tables in session state so examiners can modify values live
if "recipes_df" not in st.session_state:
    st.session_state["recipes_df"] = default_recipes.copy()
if "purchases_df" not in st.session_state:
    st.session_state["purchases_df"] = default_purchases.copy()

# Run Core Engines
audit_result = reconcile_payouts(pos_df, agg_df, contracted_commission_pct=contracted_comm)
inv_df = analyze_inventory_variance(pos_df, st.session_state["recipes_df"], st.session_state["purchases_df"])
kitchen_leakage_inr = round(float(inv_df["Leakage_Value_INR"].sum()), 2)
total_combined_savings = round(audit_result["total_recoverable_inr"] + kitchen_leakage_inr, 2)
leakage_pct_of_sales = round((total_combined_savings / audit_result["total_gross_sales"]) * 100, 2) if audit_result["total_gross_sales"] else 0.0

# 3. Executive KPI Summary
st.subheader("Weekly Financial & Margin Leakage Executive Summary")
k1, k2, k3, k4 = st.columns(4)
k1.metric(
    "Weekly Gross Sales (POS)",
    f"₹{audit_result['total_gross_sales']:,.2f}",
    f"{audit_result['total_orders']} Total Orders Audited",
)
k2.metric(
    "Actual Bank Deposit",
    f"₹{audit_result['total_bank_deposit']:,.2f}",
    "Net Aggregator Settlement",
)
k3.metric(
    "Recoverable Platform Refunds",
    f"₹{audit_result['total_recoverable_inr']:,.2f}",
    f"{audit_result['flagged_orders_count']} Disputed Orders Found",
    delta_color="inverse",
)
k4.metric(
    "Total Recoverable + Stock Loss",
    f"₹{total_combined_savings:,.2f}",
    f"{leakage_pct_of_sales}% of Gross Revenue Leaked",
    delta_color="inverse",
)

# 4. Five Comprehensive Functional Modules
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "1. Platform Payout Audit & Dispute Ticket",
    "2. Kitchen Inventory & Recipe Variance (Editable)",
    "3. Vendor Bill OCR / WhatsApp Parser",
    "4. Order-Level Reconciliation Explorer",
    "5. Mathematical Audit Formulas (Documentation)",
])

with tab1:
    st.subheader("Aggregator Settlement Discrepancies (Swiggy & Zomato)")
    if data_mode == "Demo Mode: Raju's Biryani Kitchen (120 Orders)" and contracted_comm == 22.0:
        ev = evaluate_detection(audit_result["discrepancies_df"])
        e1, e2, e3, e4 = st.columns(4)
        e1.metric("Planted errors", ev["planted"])
        e2.metric("Precision", f"{ev['precision']:.0%}", f"{ev['false_positives']} false positives", delta_color="off")
        e3.metric("Recall", f"{ev['recall']:.0%}", f"{ev['false_negatives']} missed", delta_color="off")
        e4.metric("F1 score", f"{ev['f1']:.2f}")
    st.caption("Flags underpayments caused by unfair cancellations, commission overcharges, missing container fees, and unverified penalties.")
    disc_df = audit_result["discrepancies_df"]
    if disc_df.empty:
        st.success("Zero payout discrepancies detected! All orders match contracted terms.")
    else:
        cat_summary = disc_df.groupby(["Platform", "Leakage_Category"], as_index=False)["Recoverable_INR"].sum()
        c_left, c_right = st.columns([1.2, 1])
        with c_left:
            st.markdown("**Recoverable Amount by Leakage Category (₹)**")
            chart_df = disc_df.groupby("Leakage_Category", as_index=False)["Recoverable_INR"].sum()
            st.bar_chart(chart_df.set_index("Leakage_Category")["Recoverable_INR"])
        with c_right:
            st.markdown("**Platform & Category Breakdown**")
            st.dataframe(cat_summary, width="stretch", hide_index=True)

        st.markdown("**Detailed Order-Level Dispute Schedule (Ready for Partner Support Ticket)**")
        st.dataframe(disc_df, width="stretch", hide_index=True)

        csv_bytes = disc_df.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="Download Ready-to-Submit Aggregator Dispute CSV",
            data=csv_bytes,
            file_name="aggregator_dispute_claim.csv",
            mime="text/csv",
            type="primary",
        )

with tab2:
    st.subheader("Theoretical Recipe Usage vs. Actual Raw Material Purchases")
    st.info("**Interactive Module:** Double-click any cell in the **Actual Weekly Purchases** table below to change purchased quantities and watch the variance recalculate in real time.")

    edit_col1, edit_col2 = st.columns(2)
    with edit_col1:
        st.markdown("**Standard Recipe Bill of Materials (BOM)**")
        st.session_state["recipes_df"] = st.data_editor(
            st.session_state["recipes_df"],
            width="stretch",
            hide_index=True,
            num_rows="dynamic",
        )
    with edit_col2:
        st.markdown("**Actual Weekly Vendor Purchases (Editable)**")
        st.session_state["purchases_df"] = st.data_editor(
            st.session_state["purchases_df"],
            width="stretch",
            hide_index=True,
            num_rows="dynamic",
        )

    # Recompute variance immediately after user edits
    updated_inv_df = analyze_inventory_variance(pos_df, st.session_state["recipes_df"], st.session_state["purchases_df"])
    st.markdown("**Computed Ingredient Variance & Financial Shrinkage Report**")
    st.dataframe(updated_inv_df, width="stretch", hide_index=True)
    st.bar_chart(updated_inv_df.set_index("Ingredient")[["Theoretical_Qty", "Purchased_Qty"]])

with tab3:
    st.subheader("Unstructured WhatsApp / Paper Vendor Bill Extractor")
    st.write(
        "Small cloud kitchens receive daily meat, dairy, and packaging invoices as plain text messages or OCR scans "
        "rather than structured ERP files. Paste any unstructured invoice text below to parse line items automatically."
    )
    sample_ocr = st.text_area(
        "Raw Supplier Invoice Text:",
        value=(
            "Raw Chicken (kg) : 14.5 kg @ ₹260\n"
            "Raw Mutton (kg) : 9.0 kg @ ₹780\n"
            "Fresh Paneer (kg) : 7.2 kg @ ₹380\n"
            "Basmati Rice (kg) : 16.5 kg @ ₹115\n"
            "Biryani Container (pcs) : 152 pcs @ ₹14"
        ),
        height=140,
    )
    if st.button("Extract & Verify Supplier Bill"):
        parsed_df = parse_unstructured_vendor_bill(sample_ocr)
        if not parsed_df.empty:
            st.dataframe(parsed_df, width="stretch", hide_index=True)
            st.success(f"Extracted {len(parsed_df)} structured line items | Total Invoice Value: ₹{parsed_df['Line_Total_INR'].sum():,.2f}")
        else:
            st.warning("No matching line items found. Follow format: Item Name : Qty unit @ ₹Rate")

with tab4:
    st.subheader("Full Joined Audit Ledger (POS vs. Aggregator Payout)")
    joined_preview = pd.merge(pos_df, agg_df, on=["Order_ID", "Platform"], how="left")
    platform_filter = st.multiselect("Filter by Platform:", options=joined_preview["Platform"].unique(), default=list(joined_preview["Platform"].unique()))
    filtered_df = joined_preview[joined_preview["Platform"].isin(platform_filter)]
    st.dataframe(filtered_df, width="stretch", hide_index=True)

with tab5:
    st.subheader("Deterministic Audit Rules & Mathematical Formulations")
    st.markdown(r"""
    PayoutCheck uses fixed rules rather than probabilistic estimation, so every flagged rupee can be traced to an order and a calculation.
    Rules B, C and D are applied to **delivered** orders only. Cancelled or rejected orders are not disputed.

    **Rule A: Unpaid cooked order**

    $$\text{If } \text{POS\_Status} \in \{\text{Prepared}, \text{Delivered}\} \land (\text{Net\_Payout} \le 0 \lor \text{Aggregator\_Status} = \text{Cancelled})$$

    $$\text{Recoverable} = (\text{Item\_Total} + \text{Packaging\_Charged}) - (\text{Item\_Total} \times r \times 1.18)$$

    **Rule B: Commission above contracted rate** (18% GST on the excess is an assumption)

    $$\text{If } \text{Commission\_Deducted} > \text{Item\_Total} \times r + 1.0$$

    $$\text{Recoverable} = (\text{Commission\_Deducted} - \text{Item\_Total} \times r) \times 1.18$$

    **Rule C: Missing packaging reimbursement**

    $$\text{If } \text{Packaging\_Charged} > \text{Packaging\_Reimbursed} + 0.50 \implies \text{Recoverable} = \text{Packaging\_Charged} - \text{Packaging\_Reimbursed}$$

    **Rule D: Delay penalty although the kitchen was on time**

    $$\text{If } \text{Penalty} > 0 \land \text{Kitchen\_Ready\_Mins} \le \text{SLA\_Mins} \implies \text{Recoverable} = \text{Penalty}$$

    **Stock variance (recipe vs. actual use)**

    $$Q_{\text{theory}}(i) = \sum_{d} \text{Units\_Sold}_d \times \text{BOM}_{d,i} \qquad Q_{\text{used}}(i) = \text{Opening}_i + \text{Purchased}_i - \text{Closing}_i$$

    $$\text{Variance\%}(i) = \frac{Q_{\text{used}} - Q_{\text{theory}}}{Q_{\text{theory}}} \times 100, \quad \text{Loss}(i) = \max(0, Q_{\text{used}} - Q_{\text{theory}}) \times C_{\text{unit}}(i) \text{ if Variance\%} > 5$$
    """)
