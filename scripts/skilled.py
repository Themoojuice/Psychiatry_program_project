"""Review public Skilled Medical psychiatry listings. Filter grade and deduplicate by reference."""
from market import AGENT,get,robotparser,error,parse,HTMLParser,time,re,LOCAL,csv,json
BASE="https://www.skilledmedical.com"
SEARCH=BASE+"/jobs/all-jobs/all-levels/psychiatry/all-locations?asc_dec=0&pg={}&psz=25&sh=&sk=&srt=1"
class Listing(HTMLParser):
    def __init__(self):
        super().__init__(); self.parts=[]; self.hidden=0
    def handle_starttag(self,t,a):
        self.hidden+=t in ("svg","script","noscript","style")
        if t=="a" and not self.hidden:
            u=parse.urljoin(BASE,dict(a).get("href") or "")
            if re.fullmatch(BASE+"/job/[0-9]+/[a-zA-Z0-9/-]+",u):
                self.parts.append("@@"+u+"@@")
    def handle_endtag(self,t):
        if t in ("svg","script","noscript","style"):
            self.hidden=max(0,self.hidden-1)
    def handle_data(self,v):
        if not self.hidden:self.parts.append(v.strip())
def scan(page):
    x=Listing();x.feed(page)
    parts=re.split(r"@@([^@]+)@@"," ".join(" ".join(x.parts).split()))
    records={}
    for i in range(1,len(parts),2):
        url,raw=parts[i:i+2]
        key=url.split("/job/")[1].split("/")[0]
        if len(raw)>len(records.get(key,["",""])[1]):
            records[key]=(url,raw)
    return records
if __name__=="__main__":
    rp=robotparser.RobotFileParser()
    try:rp.parse(get(BASE+"/robots.txt").splitlines())
    except error.HTTPError as e:
        if e.code not in (404,410): raise
        rp.parse([])
    seen=set()
    with (LOCAL/"skilled.csv").open("w",newline="",encoding="utf-8") as f:
        w=csv.writer(f);w.writerow(["page","ref","url","level","period","rate","region"])
        for pg in range(1,16):
            url=SEARCH.format(pg)
            if not rp.can_fetch(AGENT,url):print("SKIP robots");break
            time.sleep(max(5,rp.crawl_delay(AGENT) or 0))
            try:records=scan(get(url))
            except Exception as e:print("SKIP",type(e).__name__,str(e)[:80]);break
            print("PAGE",pg,len(records),len(set(records)-seen),flush=True)
            if not set(records)-seen:break
            for k,(u,raw) in records.items():
                if k in seen:continue
                seen.add(k)
                if not any(v in u.lower() for v in ("registrar","pho","cmo","rmo")):continue
                hit=re.search(r"(Senior Registrar/CMO|Registrar/PHO|Resident Medical Officer|RMO|Senior Medical Officer|CMO) Psychiatry Period (.+?) Rate (.+?) Location (.+?)(?= Ref |$)",raw)
                if hit:
                    record=[pg,k,u,*hit.groups()[:3],hit[4].split(" 1 2 3")[0][:50]]
                    w.writerow(record)
                    print("SKILLED",json.dumps(record),flush=True)
                else:
                    print("UNPARSED",k,raw[:155],flush=True)
