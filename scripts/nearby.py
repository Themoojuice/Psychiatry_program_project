"""Screen mapped public walking features. No private addresses or individual data."""
import sys,urllib.parse,urllib.request,urllib.error,time,math,json
from core import rows
def stat(r):
    lat,lon=map(float,(r["lat"],r["lon"]))
    h=2300/111195; w=h/math.cos(math.radians(lat))
    a=f"({lat-h:.6f},{lon-w:.6f},{lat+h:.6f},{lon+w:.6f})"
    q=f"""[out:json][timeout:50];(
    way["highway"~"^(footway|cycleway|path|pedestrian|track)$"]{a};
    node["shop"~"^(supermarket|convenience)$"]{a}; way["shop"~"^(supermarket|convenience)$"]{a};
    node["leisure"~"^(park|nature_reserve)$"]{a}; way["leisure"~"^(park|nature_reserve)$"]{a};
    node["highway"="bus_stop"]{a};
    node["highway"="crossing"]{a};
    );out geom;"""
    # Geometry is needed to clip lengths. A feature vertex is only a proximity proxy.
    u="https://overpass-api.de/api/interpreter?"+urllib.parse.urlencode({"data":q})
    req=urllib.request.Request(u,headers={"User-Agent":"RegionalCampusStudy/1.0 (+https://github.com/Themoojuice/Psychiatry_program_project)"})
    with urllib.request.urlopen(req,timeout=74) as f: obj=json.load(f)
    if obj.get("remark"): raise ValueError(obj["remark"][:110])
    def xy(pt): return ((pt["lat"]-lat)*111195,(pt["lon"]-lon)*111195*math.cos(math.radians(lat)))
    def dist(pt): return math.hypot(*xy(pt))
    close={k:[] for k in ("park","bus","shop","supermarket")}
    lengths={k:0 for k in ("path","footway","track","pedestrian","cycleway","sealed","unknown")}
    crossings=0
    for el in obj["elements"]:
        tags=el.get("tags",{})
        if tags.get("access") in ("no","private","customers","permit","military"): continue
        geometry=[el] if el["type"]=="node" else [p for p in el.get("geometry",[]) if p]
        if not geometry: continue
        hw=tags.get("highway")
        if hw in ("footway","path","track","pedestrian","cycleway"):
            if tags.get("foot")=="no": continue
            for p1,p2 in zip(geometry,geometry[1:]):
                a,b=xy(p1),xy(p2)
                if math.hypot((a[0]+b[0])/2,(a[1]+b[1])/2)>2000: continue
                d=math.dist(a,b)
                lengths[hw]+=d
                if tags.get("surface") in ("asphalt","concrete","paved","paving_stones"): lengths["sealed"]+=d
                elif not tags.get("surface"): lengths["unknown"]+=d
            continue
        m=min(map(dist,geometry))
        if m>2000: continue
        if hw=="crossing": crossings+=1
        group="bus" if hw=="bus_stop" else "park" if tags.get("leisure") else "shop" if tags.get("shop") else ""
        if group:
            rec=(round(m),tags.get("name","")[:60],el["type"][0]+str(el["id"]))
            close[group].append(rec)
            if tags.get("shop")=="supermarket": close["supermarket"].append(rec)
    print("TRAIL",json.dumps([r["site"],*[round(v) for v in lengths.values()],crossings,{k:[len(v),sorted(v)[:2]] for k,v in close.items()},obj.get("osm3s",{}).get("timestamp_osm_base")]),flush=True)
if __name__=="__main__":
    for r in rows("config/public_areas.csv"):
        if len(sys.argv)>1 and r["site"] not in sys.argv[1:]: continue
        if len(sys.argv)==1 and r["site"] not in {s["site"] for s in rows("config/nearby.csv")}: continue
        try: stat(r)
        except Exception as e:
            print("GAP",r["site"],type(e).__name__,str(e)[:140],flush=True)
            if getattr(e,"code",None) in (401,403,429): break
        time.sleep(16)
