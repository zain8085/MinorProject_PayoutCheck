import sys; sys.path.insert(0,".")
import sys; sys.path.insert(0,'/home/claude/PayoutCheck'); sys.path.insert(0,'/home/claude/kg_work')
import numpy as np, pandas as pd, stress_test as stress
from auditor import reconcile_payouts
from sklearn.ensemble import IsolationForest
def prf(flag, truth_orders, all_orders):
    tp=len(flag&truth_orders); fp=len(flag-truth_orders); fn=len(truth_orders-flag)
    p=tp/(tp+fp) if tp+fp else 0; r=tp/(tp+fn) if tp+fn else 0
    return tp,fp,fn
res={'rules':[0,0,0],'naive':[0,0,0],'iforest':[0,0,0]}
for s in range(50):
    pos,agg,truth=stress.week(s)
    T={o for o,_ in truth}
    d=reconcile_payouts(pos,agg)["discrepancies_df"]
    F_rules=set(d["Order_ID"]) if not d.empty else set()
    m=pos.merge(agg,on=["Order_ID","Platform"])
    exp=m.Item_Total+m.Packaging_Charged-m.Item_Total*0.22*1.18
    F_naive=set(m.Order_ID[m.Net_Bank_Payout<exp-1])
    X=pd.DataFrame({'net_ratio':m.Net_Bank_Payout/(m.Item_Total+m.Packaging_Charged),
      'comm_pct':np.where(m.Item_Total>0,m.Commission_Deducted/m.Item_Total,0),
      'pkg_ratio':m.Packaging_Reimbursed/m.Packaging_Charged,'penalty':m.Penalty_Deducted,'ready':m.Kitchen_Ready_Mins,
      'paid':(m.Net_Bank_Payout>0).astype(int)})
    iso=IsolationForest(n_estimators=200,contamination=len(T)/len(m),random_state=0).fit(X)
    F_if=set(m.Order_ID[iso.predict(X)==-1])
    for k,F in (('rules',F_rules),('naive',F_naive),('iforest',F_if)):
        a=prf(F,T,None)
        for i in range(3): res[k][i]+=a[i]
for k,(tp,fp,fn) in res.items():
    p=tp/(tp+fp);r=tp/(tp+fn);print(k,'tp',tp,'fp',fp,'fn',fn,'P=%.3f R=%.3f F1=%.3f'%(p,r,2*p*r/(p+r)))
