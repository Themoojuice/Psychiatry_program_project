"""Accept a tidy CSV from verified MTS tables. No imputation from national figures."""
from core import *
import sys
def parse(path):
    data=rows(path)
    keys=list(rows("data/mts_2026.csv")[0])
    for r in data:
        if not set(keys)<=r.keys() or r["year"]!="2026" or r["scope"] not in ("national","campus","state","service") or not r["source"] or not r["cohort"]:
            raise ValueError("Use data/mts_2026.csv columns and specify source, scope and cohort")
        if r["scope"]=="campus" and (not r["site_id"] or not r["respondents"].isdigit() or int(r["respondents"])<1):
            raise ValueError("Need known campus and denominator")
        for k in keys:
            if k.endswith("_pct"):
                v=r[k].strip().rstrip("%")
                if v.lower() in ("","n/a","suppressed","np","—","-","*","<10"): v=""
                if v and not 0<=float(v)<=100: raise ValueError(k)
                r[k]=v
    return data,keys
def pdf_check(path):
    """Cross-check the local 2026 RANZCP PDF against published pages without uploading."""
    import re,shutil,subprocess
    if not shutil.which("pdftotext"):
        raise RuntimeError("Optional PDF validation requires Poppler pdftotext")
    raw=subprocess.check_output(["pdftotext","-layout",str(path),"-"]).decode("utf-8")
    pages=raw.split("\f")
    if len(pages)<51 or "RANZCP" not in raw or "2026" not in raw:
        raise ValueError("Wrong report or scanned PDF")
    results=[]
    for item in rows("data/mts_items.csv"):
        if item["cohort"]!="RANZCP": continue
        page=pages[int(item["page"])-1]
        text=re.sub(r"\s+","",page)
        token=item["result"]+("%" if item["unit"]=="pct" else "")
        results.append(dict(measure=item["measure"],page=item["page"],value_in_page=token in text,
                         base_in_page=("n="+item["n"]) in text))
    write(LOCAL/"mts_pdf_checks.csv",results)
    # Only short de-identified numeric summaries, in physical page order.
    for line in pages[38].splitlines():
        if re.search(r"claim for the unrostered|get paid for the unrostered|Total always|n=5[0-9][0-9]|n=6[0-9][0-9]",line,re.I):
            print("Q47 layout:",line.strip()[:155])
    for result in results: print("Page check",result)

if __name__=="__main__":
    if len(sys.argv)>1 and sys.argv[1].lower().endswith(".pdf"):
        pdf_check(sys.argv[1])
        sys.exit(0)
    data,keys=parse(sys.argv[1] if len(sys.argv)>1 else "data/mts_2026.csv")
    for scope in ("national","campus","state","service"):
        write(LOCAL/("mts_"+scope+".csv"),[r for r in data if r["scope"]==scope],keys)
