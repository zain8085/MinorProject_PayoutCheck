<<<<<<< HEAD
# MinorProject_PayoutCheck
Python/Streamlit prototype for automated aggregator payout reconciliation and margin leakage detection in cloud kitchens, using rule-based audits and traceable dispute exports (Amity MCA Minor Project).
=======
# PayoutCheck

Rule-based payout reconciliation and margin leakage detection for cloud kitchens and small restaurants.
Minor Project, Amity University Online (MCA). All data in this repository is synthetic.

## Files
| File | Purpose |
|---|---|
| auditor.py | Core logic: sample data generator, payout rules A-D, stock variance rule, evaluation |
| app.py | Streamlit dashboard (the screenshots in the report) |
| stress_test.py | 50 random weeks (15,000 orders), precision/recall, sensitivity to the commission rate |
| make_chart.py | Draws Figure 4 (chart_results.png) from the code results |
| baseline.py | Compares the rules with a total-shortfall check and Isolation Forest (Table 7) |
| requirements.txt | Python packages |

## Setup (Windows / VS Code terminal)
```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```
(Mac/Linux: `source venv/bin/activate`)

## Run
```
streamlit run app.py        # dashboard; opens in the browser
python stress_test.py       # stress test and sensitivity results
python baseline.py          # baseline comparison
python make_chart.py        # Figure 4 chart, saved as chart_results.png
```
In the dashboard, download the sample POS and settlement CSVs, then upload them, or use the built-in sample data.

## Note
Synthetic data only. Test on real anonymised payout statements with the owner's permission before relying on it.
>>>>>>> d5707aa (Initial commit: MinorProject_PayoutCheck prototype)
