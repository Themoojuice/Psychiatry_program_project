"""Refresh known public ads only. Keep a separate local observation history."""
from core import *
import argparse, re, time, urllib.request, urllib.error, urllib.robotparser, urllib.parse, hashlib
from html.parser import HTMLParser

class Body(HTMLParser):
    def __init__(self):
        super().__init__(); self.hidden=0; self.parts=[]
    def handle_starttag(self,tag,attrs):
        self.hidden += tag in ('script','style','noscript')
    def handle_endtag(self,tag):
        if tag in ('script','style','noscript'): self.hidden=max(0,self.hidden-1)
    def handle_data(self,data):
        if not self.hidden: self.parts.append(data)

UA="LocumResearch/0.1"
rules={}
def observe(ad):
    url=ad["url"]
    host=urllib.parse.urlsplit(url)
    root=host.scheme+"://"+host.netloc
    if host.scheme!="https": raise ValueError("HTTPS required")
    def get(u):
        with urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":UA}),timeout=18) as f:
            return f.read(2500000).decode("utf-8","replace")
    if root not in rules:
        bot=urllib.robotparser.RobotFileParser()
        try:
            bot.parse(get(root+"/robots.txt").splitlines())
        except urllib.error.HTTPError as exc:
            # Distinguish an absent robots file from a missing job or a denial.
            if exc.code not in (404,410): raise RuntimeError("robots HTTP "+str(exc.code))
            bot.parse([])
        except Exception as exc:
            raise RuntimeError("robots unavailable "+type(exc).__name__)
        rules[root]=bot
    if not rules[root].can_fetch(UA,url): raise ValueError("robots denied")
    time.sleep(max(2,rules[root].crawl_delay(UA) or 0))
    doc=Body(); doc.feed(get(url))
    txt=" ".join(" ".join(doc.parts).split())
    digest=hashlib.sha256(txt.encode()).hexdigest()
    tags={"day":"day|daily","hour":"hour|hr","shift":"shift"}
    pat=r"\$\s*([\d,]+(?:\.\d+)?)\s*(?:/|per |a |an )\s*(day|daily|hour|hr|shift)\b"
    vals=sorted({float(v.replace(",","")) for v,unit in re.findall(pat,txt,re.I) if float(v.replace(",",""))>0 and re.fullmatch(tags.get(ad["unit"],"none"),unit,re.I)})
    return digest,vals,"review missing" if re.search(r"job (?:was )?not found",txt,re.I) and not vals else "review closed" if re.search(r"no longer available|position filled|job expired",txt,re.I) else "review text"

def drift(history):
    alerts=[]
    for i,a in enumerate(history):
        if not a.get("quote_aud") or not a["start"]: continue
        for b in history[:i]:
            if any(a[k]!=b[k] for k in ("site_id","url","role","start","end","unit","super")) or not b.get("quote_aud"): continue
            days=(date.fromisoformat(a["observed"])-date.fromisoformat(b["observed"])).days
            if not 0<days<=60 or float(b["quote_aud"])<=0: continue
            pct=100*(float(a["quote_aud"])/float(b["quote_aud"])-1)
            alerts.append(dict(site=a["site_id"],date=a["observed"],days=days,change_pct=round(pct,2),review_spike=days<=14 and pct>20.000001,url=a["url"]))
    return alerts

if __name__=="__main__":
    ap=argparse.ArgumentParser(); ap.add_argument("--refresh",action="store_true")
    args=ap.parse_args()
    ads=rows("data/vacancies.csv")
    hist=LOCAL/"reviewed.csv"
    if not hist.exists(): write(hist,[],list(ads[0]))
    if args.refresh:
        today=date.today().isoformat(); obs=[]
        for a in ads:
            try: h,r,s=observe(a)
            except Exception as exc: s,h,r=type(exc).__name__+": "+str(exc)[:80],"",[]
            obs.append(dict(date=today,site=a["site_id"],url=a["url"],status=s,sha256=h,possible_rates=str(r)))
        write(LOCAL/("snapshot-"+today+".csv"),obs)
    history=sorted(ads+rows(hist),key=lambda a:a["observed"])
    write(LOCAL/"rate_changes.csv",drift(history),["site","date","days","change_pct","review_spike","url"])
    print(len(history),"rows. Review snapshots manually before appending to local/reviewed.csv.")
