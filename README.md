# PayoutCheck

**Payout Reconciliation and Margin Leakage Detection for Cloud Kitchens and Small Restaurants**

A Python and Streamlit prototype that compares a kitchen's POS orders with the payout statement from a food delivery platform (Swiggy or Zomato). It flags orders where money is missing and explains each flag with the order, the rate and the calculation.

Minor Project, MCA, Amity University Online. All data in this repository is synthetic.

---
## Screenshots

![Dashboard](images/dashboard.png)

![Results chart](images/results_chart.png)

## What it checks

| Rule | Issue flagged |
|---|---|
| A | Order was cooked and delivered but not paid |
| B | Commission charged above the contracted rate |
| C | Packaging charge not reimbursed |
| D | Delay penalty charged although the kitchen was ready within the time limit |
| Stock | Ingredient use above the recipe quantity (5% tolerance) |

Every flag shows the Order ID, the amount recoverable and the reason, and can be exported as a dispute CSV.

## Results on synthetic data

| Test | Result |
|---|---|
| Demonstration week (120 orders) | 23 orders flagged, Rs 1,638.96 recoverable |
| 50 random weeks (15,000 orders) | Precision 100%, recall 98.95% |
| Comparison (precision / recall) | Rules 100% / 99.0%, total-shortfall check 64.5% / 99.3%, Isolation Forest 52.3% / 51.7% |

## Project structure

| File | Purpose |
|---|---|
| `auditor.py` | Core logic: sample data generator, payout rules, stock variance rule, evaluation |
| `app.py` | Streamlit dashboard |
| `stress_test.py` | 50-week stress test and sensitivity to the commission rate |
| `baseline.py` | Comparison with a total-shortfall check and Isolation Forest |
| `make_chart.py` | Draws the results chart (`chart_results.png`) |
| `requirements.txt` | Python packages |

## Setup

Python 3.9 or newer is needed.

```bash
python -m venv venv
venv\Scripts\activate          # Windows
source venv/bin/activate       # Mac / Linux
pip install -r requirements.txt
```

## Usage

```bash
streamlit run app.py           # opens the dashboard in the browser
python stress_test.py          # stress test and sensitivity results
python baseline.py             # baseline comparison
python make_chart.py           # saves chart_results.png
```

## Limitations

## Limitations

- This is a prototype built for a minor project, not a production system.
- The data is synthetic, and the generator was written for this study.
- The commission rate, fees and GST values are assumptions and must match the platform contract.
- The app needs a shared Order ID in both files and one fixed file layout.
- Test on real, anonymised payout statements, with the owner's permission, before relying on it.
