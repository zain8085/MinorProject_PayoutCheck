import sys, random, statistics as st
sys.path.insert(0,'.')
import pandas as pd
from auditor import reconcile_payouts
MENU=[("A",300.0,20.0),("B",280.0,20.0),("C",420.0,25.0),("D",120.0,10.0),("E",199.0,15.0),("F",350.0,20.0)]
CAT={"U":"Unpaid Cooked Order (Unfair Cancellation)","C":"Commission Rate Overcharge","P":"Missing Packaging Reimbursement","D":"Unverified Prep-Delay Penalty"}
def week(seed,n=300,contract=22.0):
    r=random.Random(seed); rate=contract/100; pos=[];agg=[];truth=set()
    for i in range(n):
        oid=f"S{seed}-{i}"; plat=r.choice(["Zomato","Swiggy"]); dish,price,pkg=r.choice(MENU); q=r.choice([1,1,1,2,3])
        food=price*q; pk=pkg*q; ready=r.randint(8,19); sla=20
        ps="Delivered"; as_="Delivered"; cr=rate; pp=pk; pen=0.0; z=r.random()
        if z<0.04: ps,as_="Cancelled by Customer","Cancelled (Customer)"; cd=g=pp=net=0.0
        elif z<0.07: ps,as_="Rejected by Kitchen","Cancelled (Merchant Fault)"; cd=g=pp=net=0.0
        elif z<0.10: ps,as_="Prepared","Cancelled (Merchant Fault)"; cd=g=pp=net=0.0; truth.add((oid,CAT["U"]))
        else:
            if r.random()<0.07: cr=r.choice([0.225,0.23,0.24,0.25,0.26,0.28,0.30]); truth.add((oid,CAT["C"]))
            if r.random()<0.07: pp=0.0; truth.add((oid,CAT["P"]))
            u=r.random()
            if u<0.03: pen=r.choice([45.0,75.0]); truth.add((oid,CAT["D"]))
            elif u<0.06: ready=r.randint(24,40); pen=r.choice([45.0,75.0])
            cd=round(food*cr,2); g=round(cd*0.18,2); net=round(food+pp-cd-g-pen,2)
        pos.append(dict(Order_ID=oid,Platform=plat,Dish_Name=dish,Qty=q,POS_Status=ps,Item_Total=food,Packaging_Charged=pk,Kitchen_Ready_Mins=ready,SLA_Mins=sla))
        agg.append(dict(Order_ID=oid,Platform=plat,Aggregator_Status=as_,Gross_Order_Value=food,Packaging_Reimbursed=pp,Commission_Deducted=cd,GST_On_Commission=g,Penalty_Deducted=pen,Net_Bank_Payout=net))
    return pd.DataFrame(pos),pd.DataFrame(agg),truth
def run(contract_assumed=22.0,weeks=50):
    P=[];R=[];F=[];miss=0;fp_t=0;tp_t=0
    for s in range(weeks):
        pos,agg,truth=week(s)
        d=reconcile_payouts(pos,agg,contracted_commission_pct=contract_assumed)["discrepancies_df"]
        found=set(zip(d["Order_ID"],d["Leakage_Category"])) if not d.empty else set()
        tp=len(truth&found);fp=len(found-truth);fn=len(truth-found)
        p=tp/(tp+fp) if tp+fp else 0;rc=tp/(tp+fn) if tp+fn else 0
        P.append(p);R.append(rc);F.append(2*p*rc/(p+rc) if p+rc else 0);tp_t+=tp;fp_t+=fp;miss+=fn
        if s==0 and contract_assumed==22.0:
            from collections import Counter
            print('missed examples week0:',[ (a,b[:12]) for a,b in list(truth-found)[:5]])
    return dict(weeks=weeks,orders=300*weeks,prec_mean=st.mean(P),prec_min=min(P),rec_mean=st.mean(R),rec_min=min(R),f1=st.mean(F),tp=tp_t,fp=fp_t,fn=miss)
if __name__=='__main__':
    print(run()); print(run(20.0)); print(run(24.0))
