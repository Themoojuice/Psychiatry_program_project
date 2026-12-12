"""Species overlap by scientific name. Only 5 km public aggregates leave memory."""
from core import *
import urllib.parse,runpy,sys
geo=runpy.run_path(str(ROOT/"scripts/04_spatial_biome_audit.py"))
get=geo["get"]
targets={"Salticidae":48139,"Agaricomycetes":50814}
def request(endpoint,**kw):
    return get("https://api.inaturalist.org/v1/observations/"+endpoint+"?"+urllib.parse.urlencode(kw))
def pull(r,tid):
    args=dict(lat=r["lat"],lng=r["lon"],radius=5,taxon_id=tid,quality_grade="research",verifiable="true")
    results=request("species_counts",per_page=200,**args)
    if len(results["results"])!=results["total_results"]:raise ValueError("Result truncated")
    species={i["taxon"]["id"]:i["taxon"]["name"] for i in results["results"]}
    if len(species)!=results["total_results"]: raise ValueError("Duplicate taxon ID")
    observers=request("observers",per_page=1,**args)["total_results"]
    return species,observers
def collect():
    records=[];names={};observations=[]
    for r in rows("config/public_areas.csv"):
        if len(sys.argv)>1 and r["site"] not in sys.argv[1:]: continue
        for taxon,tid in targets.items():
            if geo["disabled"]:return
            try:
                species,n=pull(r,tid)
                names.update(species)
                records.append([r["site"],taxon,n,sorted(species)])
                print("POOL",json.dumps(records[-1],separators=(",",":")),flush=True)
                observations.extend(dict(site=r["site"],taxon=taxon,taxon_id=id1,name=name) for id1,name in species.items())
            except Exception as e:print("SKIP",r["site"],taxon,type(e).__name__,str(e)[:48],flush=True)
    all_names=sorted(names.items())
    for i in range(0,len(all_names),45):
        print("NAMES",json.dumps(all_names[i:i+45],separators=(",",":")),flush=True)
    if observations:write(LOCAL/"species.csv",observations)
if __name__=="__main__":collect()
