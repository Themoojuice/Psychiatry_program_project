"""Render with public aggregate names only. Personal exports are read in the browser on request."""
from core import *
tables={"j":"data/national_market","a":"data/vacancies","p":"config/public_areas","f":"data/local_fields","m":"data/local_months","s":"data/training_services","r":"data/training_programmes","w":"data/path_screen","c":"data/field_comparison","b":"data/skilled_market","d":"data/medlo_market"}
data={key:[list(row.values()) for row in rows(name+".csv")] for key,name in tables.items()}
data["states"]={"maryborough":"QLD","launceston":"TAS","north_tas":"TAS","tas_base_disputed":"TAS","bendigo":"VIC","north_vic":"VIC","bunbury":"WA","south_west_wa":"WA","central_vic":"VIC","metro_sa":"SA","metro_vic":"VIC","hobart":"TAS","metro_wa":"WA","new_town":"TAS","latrobe_traralgon":"VIC","hervey_bay":"QLD","dalby":"QLD"}
data["l"]={p[0]:{"Salticidae":[],"Agaricomycetes":[]} for p in data["p"]}
data["n"]={}
for r in rows("data/species_lists.csv"):
    i=r["inat_id"]
    data["n"][i]=[r["scientific_name"],int(r["binomial_format"])]
    data["l"][r["site"]][r["group"]].append(i)
for name in ("j","a","b","d","p","r","s"):
    for row in data[name]:
        assert any(v.startswith("https://") for v in row), (name,row[0])
for site,group,obs,count,binom,diff,new in data["c"]:
    ids=data["l"][site][group]
    assert len(set(ids))==len(ids)==int(count)
    delta=set(ids)-set(data["l"]["cairns"][group])
    assert len(delta)==int(diff)
    assert sum(data["n"][i][1] for i in delta)==int(new)
    assert sum(data["n"][i][1] for i in ids)==int(binom)
html=(ROOT/"templates/atlas.html").read_text(encoding="utf-8")
assert html.count("@@DATA@@")==1
payload=json.dumps(data,ensure_ascii=False,separators=(",",":")).replace("<",r"\u003c")
(LOCAL/"START_HERE.html").write_text(html.replace("@@DATA@@",payload),encoding="utf-8")
