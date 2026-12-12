"""Triage a permitted, redacted CSV export of public peer posts. No person scoring."""
from core import *
import sys, re, hashlib
patterns={"supervision":"supervis|consultant|second on|telehealth","fatigue":"on.call|callback|fatigue|overtime|post.call","workload":"discharg|bed block|boarding|clerical|paperwork","culture":"bull[yi]|reprisal|harass|support|safety","systems":"cerner|ieMR|EMR|paper chart|electronic record","logistics":"accommod|driv|transport|rotat"}
sources=rows(sys.argv[1] if len(sys.argv)>1 else "data/peer_signals.csv")
hits=[]; seen=set()
for r in sources:
    if not "2024-01-01"<=r["date"]<"2027-01-01": continue
    msg=" ".join(r["text"].lower().split())
    key=hashlib.sha256(msg.encode()).hexdigest()
    if key in seen: continue
    seen.add(key)
    for site in rows("config/candidate_universe.csv"):
        if not any(re.search(r"\b"+re.escape(n.strip())+r"\b",msg,re.I) for n in site["area"].split("/")): continue
        tags=[k for k,v in patterns.items() if re.search(v,msg,re.I)]
        if tags: hits.append(dict(site=site["site_id"],date=r["date"],source=r["url"],themes="|".join(tags),review="prompt only"))
write(LOCAL/"peer_review.csv",hits,["site","date","source","themes","review"])
