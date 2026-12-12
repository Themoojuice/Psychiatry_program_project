"""Incremental resident PAYG comparison. Split cross-July blocks before use."""
from core import *
def tax(x, fy):
    if fy not in (2026,2027): raise ValueError("FY is starting year, 2026 or 2027")
    return (max(0,min(x,45000)-18200)*(.15 if fy==2026 else .14)
        +max(0,min(x,135000)-45000)*.30+max(0,min(x,190000)-135000)*.37
        +max(0,x-190000)*.45+.02*x)

def compute(row):
    def n(key):
        v=float(row[key])
        if not math.isfinite(v) or v<0: raise ValueError(key)
        return v
    out=dict(site=row["site_id"],basis=row["structure"],quote=row["rate"],unit=row["unit"],
             cash="",income_tax_and_levy="",employer_super="",reserve="",disposable="",time="",per_hour="",status="No input")
    if not row["rate"] or not row["other_income"]: return out
    mode=row["structure"]; fy=int(row["fy"])
    if row["unit"] not in ("hour","day") or mode not in ("PAYG plus","PAYG inclusive","Direct casual","ABN reserve"):
        raise ValueError("Unknown basis")
    d=n("days"); h=n("paid_hours_day"); sg=n("super_pct")/100
    if not d or not h: raise ValueError("Positive days and paid hours required")
    block=n("rate")*d*(h if row["unit"]=="hour" else 1)
    base=block/(1+sg) if mode=="PAYG inclusive" else block
    gross=base+n("callback_pay"); prior=n("other_income")
    if prior<40000: raise ValueError("Full levy model requires at least $40,000 other income")
    due=tax(prior+gross,fy)-tax(prior,fy)
    reserve=base*sg if mode=="ABN reserve" else 0
    employer=0 if mode=="ABN reserve" else base*sg
    costs=sum(n(k) for k in ("housing","airfare","indemnity","fees","other_cost"))
    hours=d*(h+n("unpaid_hours_day")+n("commute_hours_day"))+n("onboard_hours")+n("travel_hours")+n("callback_hours")
    net=gross-due-reserve-costs
    vals=[gross,due,employer,reserve,net,hours,net/hours]
    out.update(zip(list(out)[4:11],(round(v,2) for v in vals)))
    out["status"]="Standalone illustration only"
    return out
if __name__=="__main__":
    import sys
    write(LOCAL/"financial_comparison.csv",[compute(r) for r in rows(sys.argv[1] if len(sys.argv)>1 else "data/pay_inputs.csv")])
