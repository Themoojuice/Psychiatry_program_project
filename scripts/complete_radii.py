"""Complement the five early dossier surveys with the same public radii and monthly series."""
from seasonality import geo, taxa, monthly, rows, dossiers
prior={r["site"] for r in rows("data/campus_observations.csv")}
selected=[r for r in dossiers() if r["site_id"] not in prior]
if __name__=="__main__":
    if selected:
        geo["sweep"](selected,True)
        monthly(selected)
    else:
        print("No outstanding public dossier points")
