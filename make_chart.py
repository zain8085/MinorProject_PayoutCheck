"""Creates Figure 4 of the report (chart_results.png).
(a) recoverable amount by issue type on the demonstration week (sample data in auditor.py)
(b) precision and recall of the rules over 50 random weeks when the commission rate entered is 20-24%
Run:  python make_chart.py
"""
import sys
sys.path.insert(0, ".")
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from auditor import generate_sample_datasets, reconcile_payouts
import stress_test

pos, agg, _, _ = generate_sample_datasets()
d = reconcile_payouts(pos, agg, contracted_commission_pct=22.0)["discrepancies_df"]
g = d.groupby("Leakage_Category")["Recoverable_INR"].agg(["sum", "count"]).sort_values("sum")
print(g)

rates = [20, 21, 22, 23, 24]
prec, rec = [], []
for r in rates:
    res = stress_test.run(float(r), 50)
    prec.append(res["prec_mean"] * 100)
    rec.append(res["rec_mean"] * 100)
print(list(zip(rates, prec, rec)))

plt.rcParams["font.family"] = "serif"
fig, (a, b) = plt.subplots(1, 2, figsize=(11, 4.2))
a.barh([f"{k} ({int(c)})" for k, c in zip(g.index, g["count"])], g["sum"], color="#2e6f9e")
for i, v in enumerate(g["sum"]):
    a.text(v + 15, i, f"Rs {v:,.2f}", va="center", fontsize=8)
a.set_xlabel("Amount recoverable (Rs)")
a.set_title("(a) Where the money is lost", fontsize=10)
b.plot(rates, prec, "o-", color="#c0392b", label="Precision")
b.plot(rates, rec, "s--", color="#2e6f9e", label="Recall")
b.axvline(22, color="gray", ls=":", lw=0.8)
b.set_xlabel("Commission rate entered in the tool (%)")
b.set_ylabel("Percent")
b.set_xticks(rates)
b.set_title("(b) Accuracy depends on the rate entered", fontsize=10)
b.legend()
for ax in (a, b):
    ax.spines[["top", "right"]].set_visible(False)
plt.tight_layout()
plt.savefig("chart_results.png", dpi=200)
print("saved chart_results.png")
