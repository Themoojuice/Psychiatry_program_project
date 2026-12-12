"""Supplement the campus audit with aggregate month-of-year counts and ALA rank checks."""
import sys,json,urllib.parse,runpy
from core import *
geo=runpy.run_path(str(ROOT/"scripts/04_spatial_biome_audit.py"))
get=geo["get"]
taxa={**geo["taxa"],"Agaricomycetes":50814}
def request(path,**params):
    return get(path+"?"+urllib.parse.urlencode(params))

def audit():
    for name,tid in taxa.items():
        try:
            v=get("https://api.inaturalist.org/v1/taxa/"+str(tid))["results"][0]
            print("TAXON",json.dumps([name,v["id"],v["name"],v.get("is_active")]),flush=True)
            if v["name"]!=name or not v.get("is_active"): raise ValueError("Check mapping")
        except Exception as e: print("TAXON error",name,type(e).__name__)
    for token in ["Myxomycetes","Myxogastria","Myxomycota","Physarum"]:
        try:
            data=request("https://bie.ala.org.au/ws/search",q=token,pageSize=5)
            rows1=data["searchResults"]["results"]
            print("BIENAME",token,json.dumps([[t.get(k) for k in ("name","rank","taxonomicStatus","class","phylum")] for t in rows1[:4]]),flush=True)
        except Exception as e: print("BIE error",token,type(e).__name__)
    base_url="https://biocache-ws.ala.org.au/ws/occurrences/search"
    for query in ["class:Myxogastrea","genus:Physarum","class:Myxogastria","class:Myxomycetes","phylum:Myxomycota","order:Physarales","class:Myxomycetia"]:
        try:
            d=request(base_url,q=query,facets="class,phylum",pageSize=0)
            print("ALA_RANK",query,d["totalRecords"],json.dumps([(v.get("fieldName"),[m.get("label") for m in v.get("fieldResult",[])[:3]]) for v in d.get("facetResults",[]) if v.get("fieldName") in ("class","phylum")]),flush=True)
        except Exception as e: print("ALA error",query,type(e).__name__)
def monthly(sites=None):
    data=[]
    for d in (dossiers() if sites is None else sites):
        s=d["spatial_and_biome"]
        for km in (15,50):
            for taxon,tid in taxa.items():
                params=dict(lat=s["lat"],lng=s["lon"],radius=km,taxon_id=tid,quality_grade="research",verifiable="true",date_field="observed",interval="month_of_year")
                try:
                    obj=request("https://api.inaturalist.org/v1/observations/histogram",**params)["results"]["month_of_year"]
                    if not obj or not all(str(i) in obj for i in range(1,13)): raise ValueError("Missing month")
                    series=[int(obj[str(i)]) for i in range(1,13)]
                    data.append([d["site_id"],km,taxon,*series])
                    print("MONTHS",json.dumps(data[-1]),flush=True)
                except Exception as e: print("MONTHS error",d["site_id"],km,taxon,str(e)[:60],flush=True)
    with (LOCAL/"months.csv").open("w",newline="") as f:
        w=csv.writer(f);w.writerow(["site","km","taxon",*range(1,13)]);w.writerows(data)
def check_ala():
    for d in dossiers():
        s=d["spatial_and_biome"]
        for km in (5,15,50):
            obj=request("https://biocache-ws.ala.org.au/ws/occurrences/search",q="class:Myxogastrea",lat=s["lat"],lon=s["lon"],radius=km,pageSize=0)
            print("SLIME",json.dumps([d["site_id"],km,obj["totalRecords"]]),flush=True)

if __name__=="__main__":
    if "--ala-only" not in sys.argv:
        audit()
        monthly()
    check_ala()
