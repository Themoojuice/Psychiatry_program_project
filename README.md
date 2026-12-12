# Regional psychiatry in 2027

A first assessment of Australian psychiatry registrar and PHO locums, with a separate review of pathways into accredited 2028 training. Public snapshot assembled 12–13 December 2026. All currency is AUD.

**Five site dossiers, zero cleared appointments.** Maryborough is the clearest dated January community lead. Verify the actual day length and extension first. Mildura is a training enquiry. Launceston needs a proper call roster. Seek fresh dates in Bunbury and confirm eligibility for a partial Bendigo block. These are enquiry priorities. Without a written roster and an independent registrar check there is no defensible safety ranking.

## Start here

- [Download all files](https://github.com/Themoojuice/Psychiatry_program_project/archive/refs/heads/main.zip), extract and open **outputs/finalist_scorecard.html** in a browser. The file works offline. Only external evidence and map links use the internet.
- Read the [2027 playbook and ten questions](outputs/2027_execution_playbook.md), [screening log](outputs/elimination_log.md), [travel rules](outputs/mobility.md), [financial scenarios](outputs/financial_comparison.csv) and [source notes](outputs/evidence.md).
- Read [field results and limitations](outputs/field_results.md). Explore [search circles](outputs/search_areas.geojson) and [taxon queries](outputs/field_queries.csv). Approximate public campus centres are not housing, route endpoints, biological records or access permissions.
- Review [Maryborough](dossiers/maryborough.yaml), [Launceston](dossiers/launceston.yaml), [Mildura](dossiers/mildura.yaml), [Bendigo](dossiers/bendigo.yaml) and [Bunbury](dossiers/bunbury.yaml).

## Two alternatives for the gap

[Traralgon West](https://medrecruit.medworld.com/jobs/registrar/psychiatry-consultant-liaison/jn00373569) advertises liaison work to 29 January. A partial term would need written approval. [New Town](https://medrecruit.medworld.com/jobs/registrar/psychiatry/jn00374531) advertises a separate eight-week psychiatry CMO block starting 1 February. Check eligibility and the 24-hour wording. The combined calendar is a contingency with a weekend for interstate relocation. New Town is outside the primary regional filter. See [the calendar stress test](outputs/2027_execution_playbook.md#calendar-stress-test) before comparing these packages.

## Evidence boundaries

The [universe](config/candidate_universe.csv) contains 34 locations including 29 watch areas. [Advertisements](data/vacancies.csv) are discovery records, not unique vacancies or live confirmations. Dates reflect review, not first posting. Syndicated or repeated agency ads cannot corroborate safety. No contemporary campus MTS value, named accommodation, actual hours, individual indemnity quote or guaranteed 2028 post has been established. Open questions remain visible. No contact, application or booking is made by this code.

Keep personal data, roster records, private addresses and any correspondence completely outside version control. This repository is public. Work on a private local copy. Never upload regenerated reports containing private data. Files in local/ and private/ are ignored.

## Run locally

Python 3.10 or later. No external package needed for the offline build. Use python3 or py if appropriate.

```sh
python run.py
python -m unittest discover -s tests
```

The six numbered scripts write to local/. The separate optional scripts/seasonality.py retrieves monthly public observation totals for 15 and 50 km, without names or individual observations. The YAML files use JSON syntax, a YAML 1.2 subset, to keep the offline path dependency-free. Preserve valid JSON. Edit config/quotes.json to change scenario assumptions. Every numeric comparison is illustrative. Gross public rates are the default. Other income is blank by design. Fill it only in an offline session or a private copy.

1. **Vacancies.** Run python scripts/01_scrape_vacancies.py --refresh to rescan known public ad URLs with robots checks and delays. This is a limited watchlist, not a whole-market crawler. Review candidate prices manually, including package basis and shift changes. Append verified rows with identical headers to local/reviewed.csv. Rerun to compare matching observations up to 60 days apart. No inference from unrelated postings.
2. **Survey.** Run python scripts/02_parse_mts_2026.py private/campus.csv on a manually mapped official export matching data/mts_2026.csv. Retain scope, cohort, denominator and source. The optional PDF mode takes a downloaded 2026 RANZCP report as the argument and requires Poppler. Check the subject, question and cohort against the chart manually because a token match alone cannot establish a mapping. See data/mts_items.csv for item denominators. There is no automatic extraction from suppressed or interactive cells.
3. **Peer signals.** Run python scripts/03_reddit_sentiment.py private/posts.csv with permitted redacted extracts in date,area,text,url columns. Keywords are leads only. Do not collect private groups, user identities or patient material.
4. **Ecology.** Run python scripts/04_spatial_biome_audit.py --live --site bunbury for aggregate public counts. Check service availability, ALA fields and taxon matching before use. Blank means no verified return. Use private/habitat.csv with site,km,taxon,rarity,diversity,evidence fields for verified habitat factors in (0,1]. The discovery heuristic divides the product of those factors by log1p(unique research-grade observers per square kilometre). Zero observers leave it undefined. Counts overlap across nested radii and portals. Maratus is inside Salticidae. Agaricomycetes is a partial proxy for macrofungi. No field collection permission is implied.
5. **Pay.** Copy data/pay_inputs.csv to private/quotes.csv and run python scripts/05_net_pay_model.py private/quotes.csv. Enter other income only in the private copy. One row per independent scenario per financial year. See [modelling limits](outputs/evidence.md).
6. **Decision.** Run python scripts/06_build_dashboard.py after updating local copies of the dossiers. Every gate and domain requires two independently verified source families in its evidence array. Confirm their independence manually. Use pass, fail or unknown. A confirmed fail excludes the job. An incomplete check prevents scoring. Scores are 0–100, weighted and normalised with a single 15-point penalty if any domain is below 40. Scores floor at zero. A live score of 80 prompts review, never automatic acceptance. Dashboard edits are temporary.

### Optional local route analysis

Use OSMnx 2.x with NetworkX and scikit-learn. Download a general public-area WGS84 walking graph first, without disclosing a private address. Retain surface and maxspeed tags and add elevations locally if available. Put the GraphML file under private/. Run python scripts/04_spatial_biome_audit.py --routes private/routes.csv with fields graph,destination,from_lat,from_lon,to_lat,to_lon. Include hospital entrance, supermarket and trailhead rows. The script returns network distance, snapping offsets, sealed lower bound, unknown surfaces, speed tags and optional slope. Check crossings, lighting, gradients, access and street imagery by hand. A shortest walk is not a legal board route.

## Remaining work

Resolve current employer, contract, two-source safety evidence and housing. Refresh public vacancy data and targeted direct pathways, especially regional SA. Add local denominators, independently reviewed eligible rates and verified habitat assessments. Confirm actual dates for 2028 entry. No agency endorsements or paid arrangements are inferred.
