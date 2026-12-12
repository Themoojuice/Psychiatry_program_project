"""Reproducible research-grade iNaturalist aggregates at public reference locations."""
from core import *
import runpy,urllib.parse,sys
api=runpy.run_path(str(ROOT/"scripts/04_spatial_biome_audit.py"))
get=api["get"]
taxa=dict(api["taxa"])
base="https://api.inaturalist.org/v1/"
def query(endpoint,**kw):
    return get(base+endpoint+"?"+urllib.parse.urlencode(kw))
def collect():
    allsites=rows("config/public_areas.csv")
    focus={r["site"] for r in rows("config/nearby.csv")}|{"cairns","austin","royal_melbourne","rbwh","alice_springs","darwin"}
    for target in ("Collembola","Ascomycota"):
        try:
            hit=next(t for t in query("taxa",q=target,is_active="true")["results"] if t.get("name")==target and t.get("is_active"))
            taxa[target]=hit["id"]
        except Exception as e: print("UNRESOLVED",target,type(e).__name__,flush=True)
    print("GROUPS",json.dumps(taxa),flush=True)
    if len(sys.argv)>1: allsites=[s for s in allsites if s["site"] in sys.argv[1:]]
    for r in allsites:
        sid=r["site"]
        for km in ([5,1,15,50] if sid in ("latrobe_traralgon","new_town") else ([5,1] if sid in focus else [5])):
            targets=list(taxa) if km==5 else list(taxa)[:4]
            counts=[]
            for name in targets:
                if api["disabled"]: return
                opts=dict(lat=r["lat"],lng=r["lon"],radius=km,taxon_id=taxa[name],quality_grade="research",verifiable="true")
                try:
                    d=query("observations/species_counts",per_page=1,**opts)
                    counts.append(d["total_results"])
                except Exception as e:
                    print("MISSED",sid,km,name,type(e).__name__,flush=True)
                    counts.append(None)
            print("COUNTS",json.dumps([sid,km,*counts]),flush=True)
        if sid in focus:
            for group in ["Salticidae","Agaricomycetes","Myxomycetes"]:
                try:
                    m=query("observations/histogram",lat=r["lat"],lng=r["lon"],radius=5,taxon_id=taxa[group],quality_grade="research",verifiable="true",date_field="observed",interval="month_of_year")["results"]["month_of_year"]
                    print("BYMONTH",json.dumps([sid,5,group,*[int(m[str(i)]) for i in range(1,13)]]),flush=True)
                except Exception as e: print("MISSED",sid,group,type(e).__name__,flush=True)
if __name__=="__main__": collect()
