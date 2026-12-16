"""Public test fixtures have no person-specific inputs or network access."""
import unittest, runpy, sys, copy, csv, json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/"scripts"))
from core import read,rows,dossiers,decide

def module(prefix):
    return runpy.run_path(str(next((root/"scripts").glob(prefix+"_*.py"))))

class Screening(unittest.TestCase):
    def setUp(self):
        self.cfg=read("config/weights.yaml")
        self.site=copy.deepcopy(dossiers()[0])
    def clear(self):
        for g in self.site["gates"].values(): g.update(result="pass",evidence=["source A","source B"])
        for d in self.site["domains"].values(): d.update(score=80,evidence=["source A","source B"])
    def test_no_manufactured_clearance(self):
        self.assertEqual(len(dossiers()),10)
        self.assertEqual(len(rows("config/candidate_universe.csv")),34)
        for d in dossiers(): self.assertEqual(decide(d,self.cfg),("HOLD",None))
    def test_mandatory_driving(self):
        self.clear()
        self.site["gates"]["driving"]["result"]="unknown"
        self.assertEqual(decide(self.site,self.cfg),("HOLD",None))
        self.site["gates"]["driving"]["result"]="fail"
        self.assertEqual(decide(self.site,self.cfg),("EXCLUDE",None))
    def test_national_data(self):
        market=rows("data/national_market.csv")
        self.assertEqual(len(market),112)
        self.assertEqual(len({r["ad_id"] for r in market}),112)
        self.assertEqual(sum(r["detail"]=="read" for r in market),64)
        self.assertEqual(sum(r["index_end"]>="2027-02-01" for r in market),9)
        self.assertEqual(len(rows("data/training_programmes.csv")),15)
        self.assertEqual(sum(int(r["published_number"]) for r in rows("data/training_services.csv") if r["state"]=="VIC"),113)
        self.assertEqual(len(rows("config/public_areas.csv")),55)
        five={r["site"]:r for r in rows("data/local_fields.csv") if r["km"]=="5"}
        self.assertEqual(len(five),55)
        for d in dossiers():
            self.assertEqual(int(five[d["site_id"]]["Salticidae"]),d["spatial_and_biome"]["campus_counts"]["5"]["Salticidae"])
    def test_penalty_once(self):
        self.clear()
        self.assertEqual(decide(self.site,self.cfg),("SCORED",80))
        self.site["domains"]["clinical"]["score"]=30
        self.site["domains"]["net"]["score"]=20
        self.assertEqual(decide(self.site,self.cfg),("SCORED",35))
    def test_no_score_bypass(self):
        self.clear()
        self.site["gates"]["cover"]["result"]="fail"
        self.assertEqual(decide(self.site,self.cfg),("EXCLUDE",None))
        self.site["gates"]["cover"]["evidence"]=["Copy"," copy "]
        self.assertEqual(decide(self.site,self.cfg),("HOLD",None))
    def test_no_blank_to_zero(self):
        self.clear(); self.site["domains"]["clinical"]["score"]=None
        self.assertEqual(decide(self.site,self.cfg),("NEEDS DATA",None))
    def test_finance(self):
        pay=module("05")
        inp=rows("data/pay_inputs.csv")
        self.assertTrue(all(not r["other_income"] for r in inp))
        self.assertTrue(all(pay["compute"](r)["per_hour"]=="" for r in inp))
        self.assertAlmostEqual(pay["tax"](45000,2026)-.02*45000,4020)
        self.assertAlmostEqual(pay["tax"](45000,2027)-.02*45000,3752)
        self.assertAlmostEqual(pay["tax"](190000,2026)-.02*190000,51370)
        row=dict(inp[0],other_income="45000",rate="112",days="1",unit="hour",paid_hours_day="1",structure="PAYG inclusive")
        self.assertEqual(pay["compute"](row)["cash"],100)
        self.assertEqual(pay["compute"](row)["disposable"],68)
    def test_dates_and_drift(self):
        from datetime import date
        ads=rows("data/vacancies.csv")
        for r in ads:
            self.assertTrue(r["url"].startswith("https://") and not any(c.isspace() for c in r["url"]))
            if r["start"]: self.assertLessEqual(date.fromisoformat(r["start"]),date.fromisoformat(r["end"]))
        a=dict(ads[0],quote_aud="100")
        b=dict(a,observed="2026-12-26",quote_aud="121")
        drift=module("01")["drift"]
        self.assertTrue(drift([a,b])[0]["review_spike"])
        self.assertFalse(drift([a,dict(b,quote_aud="120")])[0]["review_spike"])
        self.assertEqual(drift([a,dict(b,unit="hour")]),[])
    def test_geography(self):
        x=module("04")
        self.assertIsNone(x["discovery"](1,1,0,5))
        self.assertGreater(x["discovery"](1,1,2,5),x["discovery"](1,1,8,5))
        for area in read("outputs/search_areas.geojson")["features"]:
            g=area["geometry"]
            if g["type"]=="Polygon": self.assertEqual(g["coordinates"][0][0],g["coordinates"][0][-1])
        self.assertEqual(len(rows("outputs/field_queries.csv")),120)
    def test_field_snapshot(self):
        sites={d["site_id"]:d["spatial_and_biome"] for d in dossiers()}
        data=rows("data/campus_observations.csv")
        self.assertEqual(len(data),120)
        items={(r["site"],int(r["km"]),r["taxon"]):r for r in data}
        for s in {i[0] for i in items}:
            g=sites[s]
            for t in ("Salticidae","Maratus","Myxomycetes","Agaricomycetes"):
                for k in (5,15,50):
                    r=items[s,k,t]
                    self.assertEqual(int(r["inat_species"]),g["campus_counts"][str(k)][t])
                    self.assertGreaterEqual(int(r["ala_occurrences"]),0)
                    if t=="Myxomycetes": self.assertEqual(r["ala_query"],"class:Myxogastrea")
                for key in ("inat_species","inat_observers","ala_occurrences"):
                    vals=[int(items[s,k,t][key]) for k in (5,15,50)]
                    self.assertEqual(vals,sorted(vals))
        months=rows("data/seasonality.csv")
        self.assertEqual(len(months),80)
        self.assertEqual({(r["site"],int(r["km"]),r["taxon"]) for r in months},{k for k in items if k[1]!=5})
        self.assertTrue(all(len(r)==15 and all(int(x)>=0 for x in list(r.values())[3:]) for r in months))
    def test_national_stays_national(self):
        records,keys=module("02")["parse"]("data/mts_2026.csv")
        self.assertEqual(records[0]["scope"],"national")
        self.assertEqual(records[0]["site_id"],"")
        self.assertEqual(records[0]["unrostered_overtime_pct"],"")
if __name__=="__main__": unittest.main()
