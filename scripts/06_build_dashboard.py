"""Render only to ignored local/ by default. All embedded fields are visible to readers."""
from core import *
base=read("config/weights.yaml")
quotes=read("config/quotes.json")
sites={d["site_id"]:d for d in dossiers()}
assert set(quotes)==set(sites)
records=[sites[k] for k in quotes]
scores=[]
for d in records:
    for url in d["sources"]:
        if not url.startswith("https://"): raise ValueError("HTTPS evidence links only")
    state,score=decide(d,base)
    scores.append(dict(site=d["site_id"],decision=state,score=score))
write(LOCAL/"scores.csv",scores)
template=(ROOT/"templates/dashboard.html").read_text(encoding="utf-8")
payload=json.dumps(dict(sites=records,quotes=quotes,cfg=base),ensure_ascii=False,separators=(",",":")).replace("<",r"\u003c")
assert template.count("@@DATA@@")==1
html=template.replace("@@DATA@@",payload)
for name in ("operational_review.md","evidence.md","decision.md","training_pathways.md","daily_fieldwork.md","2027_execution_playbook.md","elimination_log.md","mobility.md","field_results.md","field_queries.csv","search_areas.geojson"):
    (LOCAL/name).write_bytes((ROOT/"outputs"/name).read_bytes())
(LOCAL/"finalist_scorecard.html").write_text(html,encoding="utf-8")
