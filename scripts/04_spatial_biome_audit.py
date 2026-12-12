"""Aggregate public ecological lookups. User-supplied route work is strictly local."""
import argparse, time, urllib.parse, urllib.request, urllib.error
from core import *

taxa={"Salticidae":48139,"Maratus":53600,"Myxomycetes":47684,"Agaricomycetes":50814}
disabled=set()
def get(url):
    host=urllib.parse.urlsplit(url).netloc
    if host in disabled: raise RuntimeError("paused after rate or permission response")
    time.sleep(1.2)
    req=urllib.request.Request(url,headers={"User-Agent":"RegistrarSiteComparison/0.1"})
    try:
        with urllib.request.urlopen(req,timeout=15) as f: return json.load(f)
    except urllib.error.HTTPError as e:
        if e.code in (401,403,429): disabled.add(host)
        raise

def discovery(rarity,diversity,observers,radius):
    if observers is None or observers<=0: return None
    if not 0<rarity<=1 or not 0<diversity<=1: raise ValueError("Habitat factors in (0,1]")
    return rarity*diversity/math.log1p(observers/(math.pi*radius**2))

def circles(d,rkm):
    s=d["spatial_and_biome"]; lat=s["lat"]; lon=s["lon"]
    pts=[]
    lat1=math.radians(lat); lon1=math.radians(lon); a=rkm/6371.0088
    for j in range(120):
        bearing=-j*math.pi/60
        y=math.asin(math.sin(lat1)*math.cos(a)+math.cos(lat1)*math.sin(a)*math.cos(bearing))
        x=lon1+math.atan2(math.sin(bearing)*math.sin(a)*math.cos(lat1),math.cos(a)-math.sin(lat1)*math.sin(y))
        pts.append([round(math.degrees(x),6),round(math.degrees(y),6)])
    return {"type":"Feature","properties":{"site_id":d["site_id"],"radius_km":rkm,"approximate_origin":s["geo_note"]},"geometry":{"type":"Polygon","coordinates":[pts+[pts[0]]]}}

def sweep(sites,live,habitat=None):
    out=[]; features=[]
    active=dict(taxa)
    if live:
        try:
            for t in get("https://api.inaturalist.org/v1/taxa?q=Agaricomycetes&rank=class&is_active=true")["results"]:
                if t.get("name")=="Agaricomycetes": active["Agaricomycetes"]=int(t["id"]); break
        except Exception: pass
    for d in sites:
        g=d["spatial_and_biome"]
        for radius in (5,15,50):
            features.append(circles(d,radius))
            common=dict(lat=g["lat"],lng=g["lon"],radius=radius,quality_grade="research",verifiable="true",per_page=1)
            for name,taxid in active.items():
                a=dict(common,**({"taxon_id":taxid} if taxid else {"taxon_name":name}))
                src="https://api.inaturalist.org/v1/observations/"
                requests={"inat_species":src+"species_counts?"+urllib.parse.urlencode(a),
                          "inat_observers":src+"observers?"+urllib.parse.urlencode(a),
                          "ala_records":"https://biocache-ws.ala.org.au/ws/occurrences/search?"+urllib.parse.urlencode(dict(q={"Salticidae":"family","Maratus":"genus"}.get(name,"class")+":"+("Myxogastrea" if name=="Myxomycetes" else name),lat=g["lat"],lon=g["lon"],radius=radius,pageSize=0))}
                r=dict(site=d["site_id"],radius_km=radius,taxon=name,checked=date.today().isoformat() if live else "")
                errors=[]
                for kind,url in requests.items():
                    r[kind+"_url"]=url; r[kind]=""
                    if live:
                        try:
                            if kind.startswith("inat") and not taxid: raise ValueError("Unresolved taxon")
                            j=get(url)
                            v=j["totalRecords" if kind=="ala_records" else "total_results"]
                            if not isinstance(v,int) or v<0: raise ValueError()
                            r[kind]=v
                        except Exception as e: errors.append(kind+" "+str(e)[:75])
                r["discovery_index"]=""
                for x in (habitat or []):
                    if x["site"]==d["site_id"] and int(x["km"])==radius and name==x["taxon"] and r["inat_observers"] and x["evidence"]:
                        r["discovery_index"]=discovery(float(x["rarity"]),float(x["diversity"]),r["inat_observers"],radius)
                r["status"]=" | ".join(errors) or ("Check taxon mapping and scope" if live else "planned")
                out.append(r)
                if live: print("AGGREGATE",json.dumps([r[k] for k in ("site","radius_km","taxon","inat_species","inat_observers","ala_records","status")]+[taxid]),flush=True)
    write(LOCAL/"radii.csv",out)
    (LOCAL/"radii.geojson").write_text(json.dumps({"type":"FeatureCollection","features":features}),encoding="utf-8")

def route(path):
    # Read an existing public-area walking network so a private address never
    # leaves this device. Optional elevations must already be on graph nodes.
    import osmnx as ox, networkx as nx
    report=[]
    for r in rows(path):
        graph=ox.load_graphml(filepath=ROOT/"private"/Path(r["graph"]).name)
        if "4326" not in str(graph.graph["crs"]): raise ValueError("Use WGS84 graph")
        def snap(which):
            node,offset=ox.distance.nearest_nodes(graph,float(r[which+"_lon"]),float(r[which+"_lat"]),return_dist=True)
            if offset>100: raise ValueError("Check endpoint, nearest node more than 100 m away")
            return node,offset
        a,off1=snap("from"); b,off2=snap("to")
        pathnodes=nx.shortest_path(graph,a,b,weight="length")
        length=sealed=missing=0; grades=[]; speed=[]; surfaces=[]
        for x,y in zip(pathnodes,pathnodes[1:]):
            edge=min(graph[x][y].values(),key=lambda v:float(v["length"]))
            m=float(edge["length"]); length+=m
            surf=str(edge.get("surface","unknown")); surfaces.append(surf)
            if surf in ("asphalt","concrete","paved","paving_stones"): sealed+=m
            if surf=="unknown": missing+=m
            speed.append(str(edge.get("maxspeed","unknown")))
            if m and all("elevation" in graph.nodes[n] for n in (x,y)):
                grades.append(abs(float(graph.nodes[x]["elevation"])-float(graph.nodes[y]["elevation"]))*100/m)
        if not length: raise ValueError("Review coincident endpoints")
        report.append(dict(destination=r["destination"],network_km=round(length/1000,3),snap_gap_m=round(off1+off2),
            sealed_min_pct=round(100*sealed/length,1),unknown_surface_pct=round(100*missing/length,1),
            surfaces="|".join(sorted(set(surfaces))),speed_tags="|".join(sorted(set(speed))),
            max_abs_grade_pct=round(max(grades),2) if len(grades)==len(speed) else "",
            crossings="Manual review required. Walking topology only."))
    if report: write(LOCAL/"routes.csv",report)
if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--live",action="store_true"); p.add_argument("--site")
    p.add_argument("--routes",help="Private local CSV, requires OSMnx")
    opt=p.parse_args()
    chosen=[d for d in dossiers() if not opt.site or d["site_id"]==opt.site]
    if not chosen: raise SystemExit("Unknown site")
    hab=ROOT/"private"/"habitat.csv"
    sweep(chosen,opt.live,rows(hab) if hab.exists() else [])
    if opt.routes: route(opt.routes)
