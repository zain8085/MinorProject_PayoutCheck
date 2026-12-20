
import re
from typing import Dict, List, Tuple
import pandas as pd


def generate_sample_datasets() -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Generates realistic weekly datasets for 'Raju's Biryani Kitchen' (120 orders)
    with injected real-world payout & inventory anomalies for live simulation.
    """
    pos_rows = []
    agg_rows = []

    menu = [
        ("Chicken Dum Biryani", 300.0, 20.0),
        ("Paneer Tikka Biryani", 280.0, 20.0),
        ("Mutton Hyderabadi Biryani", 420.0, 25.0),
        ("Double Ka Meetha", 120.0, 10.0),
    ]

    for i in range(1, 121):
        order_id = f"ORD-2026-{1000 + i}"
        platform = "Zomato" if i % 2 == 0 else "Swiggy"
        dish, item_total, pkg_charged = menu[i % len(menu)]
        qty = 2 if i % 7 == 0 else 1
        gross_food = item_total * qty
        gross_pkg = pkg_charged * qty
        pos_status = "Delivered"
        ready_mins = 10 + (i % 8)          # kitchen ready time in minutes (10-17)
        sla_mins = 20                      # platform's preparation SLA

        # Default clean aggregator numbers (Contracted commission = 22%, GST on comm = 18%)
        agg_status = "Delivered"
        comm_rate = 0.22
        pkg_paid = gross_pkg
        penalty = 0.0

        # LEGITIMATE cases the auditor must NOT flag (negative controls)
        if i in (5, 38, 71, 96):           # customer cancelled before cooking
            pos_status = "Cancelled by Customer"
            agg_status = "Cancelled (Customer)"
            comm_deducted = gst_on_comm = pkg_paid = net_payout = 0.0
        elif i in (23, 58, 90):            # kitchen rejected the order (genuine merchant fault)
            pos_status = "Rejected by Kitchen"
            agg_status = "Cancelled (Merchant Fault)"
            comm_deducted = gst_on_comm = pkg_paid = net_payout = 0.0
        # Anomaly 1: Unpaid Cooked Orders (Rider delay / late cancellation marked Merchant Fault)
        elif i in (14, 47, 83, 109):
            pos_status = "Prepared"
            agg_status = "Cancelled (Merchant Fault)"
            comm_deducted = 0.0
            gst_on_comm = 0.0
            pkg_paid = 0.0
            net_payout = 0.0
        else:
            # Anomaly 2: Silent Commission Rate Overcharge (28% instead of contracted 22%)
            if i in (9, 22, 35, 51, 68, 79, 94, 112):
                comm_rate = 0.28

            # Anomaly 3: Missing Packaging Reimbursement
            if i in (18, 31, 44, 62, 75, 88, 103, 117):
                pkg_paid = 0.0

            # Anomaly 4: Unjustified Prep-Delay Penalty (kitchen was ready within SLA)
            if i in (27, 66, 99):
                penalty = 75.0
            # Legitimate penalty: kitchen really was late, so penalty is valid
            if i in (11, 52, 87):
                ready_mins = 28
                penalty = 45.0

            comm_deducted = round(gross_food * comm_rate, 2)
            gst_on_comm = round(comm_deducted * 0.18, 2)
            net_payout = round(gross_food + pkg_paid - comm_deducted - gst_on_comm - penalty, 2)

        pos_rows.append({
            "Order_ID": order_id,
            "Platform": platform,
            "Dish_Name": dish,
            "Qty": qty,
            "POS_Status": pos_status,
            "Item_Total": gross_food,
            "Packaging_Charged": gross_pkg,
            "Kitchen_Ready_Mins": ready_mins,
            "SLA_Mins": sla_mins,
        })

        agg_rows.append({
            "Order_ID": order_id,
            "Platform": platform,
            "Aggregator_Status": agg_status,
            "Gross_Order_Value": gross_food,
            "Packaging_Reimbursed": pkg_paid,
            "Commission_Deducted": comm_deducted,
            "GST_On_Commission": gst_on_comm,
            "Penalty_Deducted": penalty,
            "Net_Bank_Payout": net_payout,
        })

    # Recipe BOM (Bill of Materials per 1 unit sold)
    recipes_df = pd.DataFrame([
        {"Dish_Name": "Chicken Dum Biryani", "Ingredient": "Raw Chicken (kg)", "Std_Qty_Per_Unit": 0.25},
        {"Dish_Name": "Chicken Dum Biryani", "Ingredient": "Basmati Rice (kg)", "Std_Qty_Per_Unit": 0.15},
        {"Dish_Name": "Chicken Dum Biryani", "Ingredient": "Biryani Container (pcs)", "Std_Qty_Per_Unit": 1.0},
        {"Dish_Name": "Paneer Tikka Biryani", "Ingredient": "Fresh Paneer (kg)", "Std_Qty_Per_Unit": 0.20},
        {"Dish_Name": "Paneer Tikka Biryani", "Ingredient": "Basmati Rice (kg)", "Std_Qty_Per_Unit": 0.15},
        {"Dish_Name": "Paneer Tikka Biryani", "Ingredient": "Biryani Container (pcs)", "Std_Qty_Per_Unit": 1.0},
        {"Dish_Name": "Mutton Hyderabadi Biryani", "Ingredient": "Raw Mutton (kg)", "Std_Qty_Per_Unit": 0.25},
        {"Dish_Name": "Mutton Hyderabadi Biryani", "Ingredient": "Basmati Rice (kg)", "Std_Qty_Per_Unit": 0.15},
        {"Dish_Name": "Mutton Hyderabadi Biryani", "Ingredient": "Biryani Container (pcs)", "Std_Qty_Per_Unit": 1.0},
        {"Dish_Name": "Double Ka Meetha", "Ingredient": "Biryani Container (pcs)", "Std_Qty_Per_Unit": 1.0},
    ])

    # Actual Weekly Raw Material Purchases (with opening/closing stock; excess chicken & container usage injected)
    purchases_df = pd.DataFrame([
        {"Ingredient": "Raw Chicken (kg)", "Opening_Stock": 1.0, "Purchased_Qty": 14.5, "Closing_Stock": 4.0, "Unit_Cost_INR": 260.0},
        {"Ingredient": "Raw Mutton (kg)", "Opening_Stock": 0.5, "Purchased_Qty": 9.0, "Closing_Stock": 0.8, "Unit_Cost_INR": 780.0},
        {"Ingredient": "Fresh Paneer (kg)", "Opening_Stock": 0.4, "Purchased_Qty": 7.2, "Closing_Stock": 0.7, "Unit_Cost_INR": 380.0},
        {"Ingredient": "Basmati Rice (kg)", "Opening_Stock": 2.0, "Purchased_Qty": 16.5, "Closing_Stock": 2.9, "Unit_Cost_INR": 115.0},
        {"Ingredient": "Biryani Container (pcs)", "Opening_Stock": 10.0, "Purchased_Qty": 152.0, "Closing_Stock": 13.0, "Unit_Cost_INR": 14.0},
    ])

    return pd.DataFrame(pos_rows), pd.DataFrame(agg_rows), recipes_df, purchases_df


def reconcile_payouts(
    pos_df: pd.DataFrame,
    agg_df: pd.DataFrame,
    contracted_commission_pct: float = 22.0,
) -> Dict[str, object]:
    """
    Deterministic Rule-Based Payout Reconciliation Engine:
    Joins POS orders with Aggregator settlement rows on Order_ID and flags all rupee leakages.
    """
    merged = pd.merge(pos_df, agg_df, on=["Order_ID", "Platform"], how="left")
    rate = contracted_commission_pct / 100.0

    discrepancies: List[Dict[str, object]] = []

    for _, row in merged.iterrows():
        order_id = row["Order_ID"]
        platform = row["Platform"]
        pos_status = str(row["POS_Status"]).strip()
        agg_status = str(row["Aggregator_Status"]).strip()
        item_total = float(row["Item_Total"])
        pkg_charged = float(row["Packaging_Charged"])
        pkg_paid = float(row["Packaging_Reimbursed"]) if pd.notna(row["Packaging_Reimbursed"]) else 0.0
        comm_deducted = float(row["Commission_Deducted"]) if pd.notna(row["Commission_Deducted"]) else 0.0
        penalty = float(row["Penalty_Deducted"]) if pd.notna(row["Penalty_Deducted"]) else 0.0
        net_payout = float(row["Net_Bank_Payout"]) if pd.notna(row["Net_Bank_Payout"]) else 0.0

        # Rule A: Unpaid Cooked / Prepared Order
        if pos_status in ("Delivered", "Prepared") and (net_payout <= 0 or "Cancelled" in agg_status):
            expected_net = round((item_total + pkg_charged) - (item_total * rate * 1.18), 2)
            discrepancies.append({
                "Order_ID": order_id,
                "Platform": platform,
                "Leakage_Category": "Unpaid Cooked Order (Unfair Cancellation)",
                "POS_Record": f"{pos_status} (₹{item_total:.0f})",
                "Aggregator_Record": f"{agg_status} (Paid ₹{net_payout:.0f})",
                "Recoverable_INR": expected_net,
                "Dispute_Justification": "Food prepared per POS timestamp prior to cancellation; full net settlement due.",
            })
            continue

        # Rules B-D apply only to orders that were actually delivered.
        # Cancelled / rejected orders have no commission, packaging or penalty to dispute.
        if pos_status != "Delivered":
            continue

        # Rule B: Commission Overcharge (including 18% GST impact on excess commission)
        expected_comm = round(item_total * rate, 2)
        if comm_deducted > expected_comm + 1.0:
            excess_comm_with_gst = round((comm_deducted - expected_comm) * 1.18, 2)
            actual_pct = round((comm_deducted / item_total) * 100, 1)
            discrepancies.append({
                "Order_ID": order_id,
                "Platform": platform,
                "Leakage_Category": "Commission Rate Overcharge",
                "POS_Record": f"Contracted {contracted_commission_pct:.1f}% (₹{expected_comm:.2f})",
                "Aggregator_Record": f"Charged {actual_pct}% (₹{comm_deducted:.2f})",
                "Recoverable_INR": excess_comm_with_gst,
                "Dispute_Justification": f"Commission billed at {actual_pct}% instead of contracted {contracted_commission_pct:.1f}%.",
            })

        # Rule C: Missing Packaging Fee Reimbursement
        if pkg_charged > pkg_paid + 0.5:
            missing_pkg = round(pkg_charged - pkg_paid, 2)
            discrepancies.append({
                "Order_ID": order_id,
                "Platform": platform,
                "Leakage_Category": "Missing Packaging Reimbursement",
                "POS_Record": f"Billed ₹{pkg_charged:.2f}",
                "Aggregator_Record": f"Reimbursed ₹{pkg_paid:.2f}",
                "Recoverable_INR": missing_pkg,
                "Dispute_Justification": "Configured container charge omitted from weekly payout settlement.",
            })

        # Rule D: Unverified Delay Penalty
        ready_mins = float(row["Kitchen_Ready_Mins"])
        sla_mins = float(row["SLA_Mins"])
        if penalty > 0 and ready_mins <= sla_mins:
            discrepancies.append({
                "Order_ID": order_id,
                "Platform": platform,
                "Leakage_Category": "Unverified Prep-Delay Penalty",
                "POS_Record": f"Ready in {ready_mins:.0f} min (SLA {sla_mins:.0f} min)",
                "Aggregator_Record": f"Penalty ₹{penalty:.2f}",
                "Recoverable_INR": round(penalty, 2),
                "Dispute_Justification": "Order marked food-ready within SLA window; request penalty waiver.",
            })

    disc_df = pd.DataFrame(discrepancies)
    total_gross_sales = round(float(pos_df["Item_Total"].sum() + pos_df["Packaging_Charged"].sum()), 2)
    total_bank_deposit = round(float(agg_df["Net_Bank_Payout"].sum()), 2)
    total_recoverable = round(float(disc_df["Recoverable_INR"].sum()), 2) if not disc_df.empty else 0.0

    return {
        "total_orders": len(pos_df),
        "total_gross_sales": total_gross_sales,
        "total_bank_deposit": total_bank_deposit,
        "total_recoverable_inr": total_recoverable,
        "flagged_orders_count": len(disc_df),
        "discrepancies_df": disc_df,
    }


def analyze_inventory_variance(
    pos_df: pd.DataFrame,
    recipes_df: pd.DataFrame,
    purchases_df: pd.DataFrame,
    tolerance_pct: float = 5.0,
) -> pd.DataFrame:
    """
    Compares Theoretical Raw Material Consumption (from POS sales * Recipe BOM)
    against Actual Vendor Purchases to detect kitchen wastage or pilferage.
    """
    sales_by_dish = pos_df.groupby("Dish_Name", as_index=False)["Qty"].sum()
    bom_merged = pd.merge(sales_by_dish, recipes_df, on="Dish_Name", how="inner")
    bom_merged["Theoretical_Qty"] = bom_merged["Qty"] * bom_merged["Std_Qty_Per_Unit"]

    theoretical_totals = bom_merged.groupby("Ingredient", as_index=False)["Theoretical_Qty"].sum()
    variance_df = pd.merge(purchases_df, theoretical_totals, on="Ingredient", how="left")
    variance_df["Theoretical_Qty"] = variance_df["Theoretical_Qty"].fillna(0.0)
    # Actual consumption = opening stock + purchases - closing stock
    variance_df["Actual_Used_Qty"] = (
        variance_df["Opening_Stock"] + variance_df["Purchased_Qty"] - variance_df["Closing_Stock"]
    ).round(2)
    variance_df["Variance_Qty"] = (variance_df["Actual_Used_Qty"] - variance_df["Theoretical_Qty"]).round(2)
    variance_df["Variance_Pct"] = (
        variance_df["Variance_Qty"] / variance_df["Theoretical_Qty"].replace(0, float("nan")) * 100
    ).round(1)
    flagged = variance_df["Variance_Pct"] > tolerance_pct
    variance_df["Leakage_Value_INR"] = (
        variance_df["Variance_Qty"].clip(lower=0) * variance_df["Unit_Cost_INR"]
    ).where(flagged, 0.0).round(2)
    variance_df["Status"] = flagged.map(
        {True: "Excess usage (above tolerance)", False: "Within tolerance"}
    )
    return variance_df


def parse_unstructured_vendor_bill(raw_ocr_text: str) -> pd.DataFrame:
    """
    15% Heuristic Parser Helper Module:
    Extracts structured purchase line items from messy WhatsApp/OCR vendor invoice text.
    """
    pattern = re.compile(
        r"(?P<item>[A-Za-z\s\(\)]+?)\s*[-:]\s*(?P<qty>\d+(?:\.\d+)?)\s*(?:kg|pcs|units)?\s*@\s*(?:Rs\.?|₹)?\s*(?P<rate>\d+(?:\.\d+)?)",
        re.IGNORECASE,
    )
    records = []
    for match in pattern.finditer(raw_ocr_text):
        qty = float(match.group("qty"))
        rate = float(match.group("rate"))
        records.append({
            "Extracted_Item": match.group("item").strip(),
            "Qty": qty,
            "Unit_Rate_INR": rate,
            "Line_Total_INR": round(qty * rate, 2),
        })
    return pd.DataFrame(records)

def get_ground_truth() -> set:
    """Planted anomalies in the demo dataset, as (Order_ID, Leakage_Category) pairs."""
    def oid(i):
        return f"ORD-2026-{1000 + i}"
    truth = set()
    for i in (14, 47, 83, 109):
        truth.add((oid(i), "Unpaid Cooked Order (Unfair Cancellation)"))
    for i in (9, 22, 35, 51, 68, 79, 94, 112):
        truth.add((oid(i), "Commission Rate Overcharge"))
    for i in (18, 31, 44, 62, 75, 88, 103, 117):
        truth.add((oid(i), "Missing Packaging Reimbursement"))
    for i in (27, 66, 99):
        truth.add((oid(i), "Unverified Prep-Delay Penalty"))
    return truth


def evaluate_detection(disc_df: pd.DataFrame) -> Dict[str, object]:
    """Compare flagged (Order_ID, category) pairs with the planted ground truth."""
    truth = get_ground_truth()
    found = set(zip(disc_df["Order_ID"], disc_df["Leakage_Category"])) if not disc_df.empty else set()
    tp = len(truth & found)
    fp = len(found - truth)
    fn = len(truth - found)
    precision = tp / (tp + fp) if (tp + fp) else 0.0
    recall = tp / (tp + fn) if (tp + fn) else 0.0
    f1 = 2 * precision * recall / (precision + recall) if (precision + recall) else 0.0
    return {"planted": len(truth), "true_positives": tp, "false_positives": fp,
            "false_negatives": fn, "precision": precision, "recall": recall, "f1": f1}
