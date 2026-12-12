"""Refresh only public Medrecruit search results. No authentication or applications.
Output is a dated index of leads. Open each detail page before use.
"""
from core import *
from html.parser import HTMLParser
from urllib import request,parse,error,robotparser
import re,time,hashlib,sys
ROOT_URL="https://medrecruit.medworld.com"
URL=ROOT_URL+"/jobs/listing/registrar/psychiatry"
AGENT="RegionalPlacementReview/1.0"
class Public(HTMLParser):
    def __init__(self):
        super().__init__()
        self.skip=0;self.parts=[]
    def handle_starttag(self,t,a):
        self.skip+=t in ("script","style","noscript","svg")
        if t=="a" and not self.skip:
            url=parse.urljoin(ROOT_URL,dict(a).get("href") or "")
            if re.fullmatch(ROOT_URL+r"/jobs/registrar/psychiatry[a-z-]*/[Jj][Nn]\d+/?",url):self.parts.append("@@"+url+"@@")
    def handle_endtag(self,t):
        if t in ("script","style","noscript","svg"):self.skip=max(0,self.skip-1)
    def handle_data(self,s):
        if not self.skip:self.parts.append(s.strip())
def get(url):
    with request.urlopen(request.Request(url,headers={"User-Agent":AGENT}),timeout=25) as f:
        return f.read(5000000).decode(errors="replace")
def listing(source):
    parser=Public();parser.feed(source)
    whole=" ".join(" ".join(parser.parts).split())
    items=re.split(r"@@([^@]+)@@",whole)
    found={}
    for i in range(1,len(items)-1,2):
        url,block=items[i:i+2]
        st=re.search(r"([A-Za-z' ,.-]{2,45}),\s*(New South Wales|Victoria|South Australia|Western Australia|Queensland|Tasmania|Northern Territory|Australian Capital Territory) AU\b",block)
        dt=re.search(r"(NOW|\d{1,2} \w{3} 20\d\d)\s*~\s*(\d{1,2} \w{3} 20\d\d)",block)
        amount=re.search(r"\$([\d.,]+) per (hour|day|shift)",block)
        if not st or not dt: continue
        city=st[1].split("Psychiatry")[-1].split(" - ")[-1].strip(" ,")
        found[url]=(url,city,st[2],*dt.groups(),*([amount[1],amount[2]] if amount else ["",""]))
    return found,whole
def main():
    rp=robotparser.RobotFileParser()
    try: rp.parse(get(ROOT_URL+"/robots.txt").splitlines())
    except error.HTTPError as e:
        if e.code not in (404,410): print("ROBOTS unavailable",e.code);return
        rp.parse([])
    seen=set();results=[]
    for pg in range(1,8):
        url=URL+("?page="+str(pg) if pg>1 else "")
        if not rp.can_fetch(AGENT,url): print("ROBOTS disallowed");break
        time.sleep(max(4,rp.crawl_delay(AGENT) or 0))
        try: items,raw=listing(get(url))
        except Exception as e: print("FETCH",pg,type(e).__name__,getattr(e,"code",None));break
        keys=set(items)-seen
        print("PAGE",pg,len(items),len(keys),len(raw),len(re.findall("Locum cover",raw)),flush=True)
        if not keys:break
        for k in sorted(keys):
            row=[pg,*items[k]]
            print("MARKET",json.dumps(row),flush=True)
            results.append(row)
        seen|=keys
    with (LOCAL/"market.csv").open("w",newline="",encoding="utf-8") as f:
        w=csv.writer(f);w.writerow("page url city state start end quote basis".split());w.writerows(results)
if __name__=="__main__":main()
