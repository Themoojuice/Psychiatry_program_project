# Psychiatry placements across Australia · 2027

**16 December 2026 update · 13 December baseline · AUD · 10 detailed enquiries · zero cleared bookings**

Start with [the first-quarter comparison](outputs/decision.md). Test a continuous term, then compare a January liaison or recovery-unit block with February adult outpatient work. The clinical question and the training decision have different time horizons.

- [Download the complete project](https://github.com/Themoojuice/Psychiatry_program_project/archive/refs/heads/main.zip), extract it and open **outputs/START_HERE.html**. Browse three recruitment indexes, compare two blocks, review training pathways and explore the natural history lists. Follow the scorecard link for individual net pay and six checks. The tools work offline.
- [Training](outputs/training_pathways.md) covers 15 programme entries and 47 services or locations. Look for actual epilepsy, neuropsychiatry, consultation and liaison duties, and supervised access.
- [Fieldwork](outputs/daily_fieldwork.md) covers 55 public points, 110 taxon lists, monthly activity at 13 locations and 14 neighbourhood screens. All ten dossiers now have 5, 15 and 50 km queries and 15 and 50 km seasonal series. [Travel rules](outputs/mobility.md) and actual living arrangements need independent confirmation.
- [The market snapshot](data/national_market.csv) contains 112 Australian ad IDs at 46 localities. [Skilled Medical](data/skilled_market.csv) adds a second index of 114 references including senior roles. [Medlo](data/medlo_market.csv) includes 23 NSW listings in the registrar search. [The first review](outputs/elimination_log.md) began with [34 areas](config/candidate_universe.csv) and [23 curated records](data/vacancies.csv) across agencies. They overlap. An ad ID cannot establish an unfilled vacancy.
- [Operational evidence and outstanding checks](outputs/operational_review.md) · [Playbook and ten questions](outputs/2027_execution_playbook.md) · [evidence limits](outputs/evidence.md) · [site files](dossiers) · [larger-radius survey](outputs/field_results.md).

No named staff room, local MTS result, actual hours, individual indemnity premium, guaranteed 2028 post or final placement has been established. Verify occupation, housing, roster, travel and supervision. Nothing contacts employers, represents applicants or books work.

**This project is public.** Keep personal, clinical, recruitment, route, address and financial information outside version control. Only use private offline copies for personal inputs. The local/ and private/ folders are ignored.

## Run locally

Python 3.10 or later. No external package needed for the offline build. Use python3 or py if appropriate.

```sh
python run.py
python -m unittest discover -s tests
```

The seven numbered scripts write to local/. The separate optional scripts/seasonality.py retrieves monthly public observation totals for 15 and 50 km, without names or individual observations. The YAML files use JSON syntax, a YAML 1.2 subset, to keep the offline path dependency-free. Preserve valid JSON. Edit config/quotes.json to change scenario assumptions. Every numeric comparison is illustrative. Gross public rates are the default. Other income is blank by design. Fill it only in an offline session or a private copy.

1. **Vacancies.** Run python scripts/01_scrape_vacancies.py --refresh to rescan known public ad URLs with robots checks and delays. This is a limited watchlist, not a whole-market crawler. Review candidate prices manually, including package basis and shift changes. Append verified rows with identical headers to local/reviewed.csv. Rerun to compare matching observations up to 60 days apart. No inference from unrelated postings.
2. **Survey.** Run python scripts/02_parse_mts_2026.py private/campus.csv on a manually mapped official export matching data/mts_2026.csv. Retain scope, cohort, denominator and source. The optional PDF mode takes a downloaded 2026 RANZCP report as the argument and requires Poppler. Check the subject, question and cohort against the chart manually because a token match alone cannot establish a mapping. See data/mts_items.csv for item denominators. There is no automatic extraction from suppressed or interactive cells.
3. **Peer signals.** Run python scripts/03_reddit_sentiment.py private/posts.csv with permitted redacted extracts in date,area,text,url columns. Keywords are leads only. Do not collect private groups, user identities or patient material.
4. **Ecology.** Run python scripts/04_spatial_biome_audit.py --live --site bunbury for aggregate public counts. Check service availability, ALA fields and taxon matching before use. Blank means no verified return. Use private/habitat.csv with site,km,taxon,rarity,diversity,evidence fields for verified habitat factors in (0,1]. The discovery heuristic divides the product of those factors by log1p(unique research-grade observers per square kilometre). Zero observers leave it undefined. Counts overlap across nested radii and portals. Maratus is inside Salticidae. Agaricomycetes is a partial proxy for macrofungi. No field collection permission is implied.
5. **Pay.** Copy data/pay_inputs.csv to private/quotes.csv and run python scripts/05_net_pay_model.py private/quotes.csv. Enter other income only in the private copy. One row per independent scenario per financial year. See [modelling limits](outputs/evidence.md).
6. **Decision.** Run python scripts/06_build_dashboard.py after updating local copies of the dossiers. Every gate and domain requires two independently verified source families in its evidence array. Confirm their independence manually. Use pass, fail or unknown. A confirmed fail excludes the job. An incomplete check prevents scoring. Scores are 0–100, weighted and normalised with a single 15-point penalty if any domain is below 40. Scores floor at zero. A live score of 80 prompts review, never automatic acceptance. Dashboard edits are temporary.

7. **Atlas.** The final script rebuilds the offline comparison from the public CSVs. Import life-list names only through the local interface. Use scripts/market.py and scripts/skilled.py for optional public index refreshes. Review and reconcile details before updating the published tables.

### Optional local route analysis

Use OSMnx 2.x with NetworkX and scikit-learn. Download a general public-area WGS84 walking graph first, without disclosing a private address. Retain surface and maxspeed tags and add elevations locally if available. Put the GraphML file under private/. Run python scripts/04_spatial_biome_audit.py --routes private/routes.csv with fields graph,destination,from_lat,from_lon,to_lat,to_lon. Include hospital entrance, supermarket and trailhead rows. The script returns network distance, snapping offsets, sealed lower bound, unknown surfaces, speed tags and optional slope. Check crossings, lighting, gradients, access and street imagery by hand. A shortest walk is not a legal board route.

## Remaining work

Resolve current employer, contract, two-source safety evidence and housing. Refresh public vacancy data and targeted direct pathways, especially regional SA. Add local denominators, independently reviewed eligible rates and verified habitat assessments. Confirm actual dates for 2028 entry. No agency endorsements or paid arrangements are inferred.
