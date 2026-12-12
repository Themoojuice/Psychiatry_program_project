# Field days around the five campuses

**13 December 2026 · Brisbane time** · [All 60 searches with observer density and Atlas records](../data/campus_observations.csv) · [Monthly totals](../data/seasonality.csv) · [Open a live search](field_queries.csv) · [Map the circles](search_areas.geojson)

## What matters for a placement

- **Maryborough in January.** Its inner 5 km circle already has 22 recorded jumping spider species. Across 50 km the biggest historical month by observations is January. Within 15 km the peak is October. A day off and an hour after work can produce different priorities.
- **Launceston in autumn and winter.** The local 5 km circle contains 94 recorded Agaricomycetes species. May and June tie at 407 observations each over 50 km. Slime moulds jump from 6 recorded species at 15 km to 91 at 50 km. The Atlas shows a similar geographic concentration, from 27 to 2,176 occurrences. Check access and a lift before valuing the outer circle. These numbers apply to the hospital area and cannot be assigned to a job with an unresolved base.
- **Mildura or Bunbury in spring.** The September peak for *Maratus* around Mildura is based on just 25 observations across years. Bunbury has 12 recorded species over 50 km and a peak of 33 observations in October. Five occur within 5 km. Check access, range and current weather before choosing a field day.
- **Bendigo as a hedge.** Its local 15 km survey ties Mildura on recorded jumping spiders, with 52 observers compared with 18. A low observer count could reflect poor access or unsuitable habitat. It is a reason to check habitat, never proof of undiscovered species.

## Research-grade iNaturalist species totals

Observer counts in the last column apply to jumping spiders only. *Maratus* is a subset of the preceding column. Agaricomycetes covers only part of the macrofungal community.

| Campus | km | Salticidae | Maratus | Myxomycetes | Agaricomycetes | Spider observers |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Maryborough | 5 | 22 | 4 | 1 | 27 | 22 |
| Maryborough | 15 | 29 | 5 | 1 | 32 | 29 |
| Maryborough | 50 | 53 | 8 | 3 | 124 | 121 |
| Launceston | 5 | 14 | 4 | 5 | 94 | 28 |
| Launceston | 15 | 14 | 4 | 6 | 110 | 38 |
| Launceston | 50 | 17 | 5 | 91 | 270 | 52 |
| Mildura | 5 | 8 | 2 | 1 | 18 | 13 |
| Mildura | 15 | 16 | 4 | 1 | 31 | 18 |
| Mildura | 50 | 23 | 5 | 3 | 39 | 20 |
| Bendigo | 5 | 6 | 2 | 2 | 56 | 28 |
| Bendigo | 15 | 16 | 5 | 3 | 94 | 52 |
| Bendigo | 50 | 26 | 8 | 6 | 159 | 99 |
| Bunbury | 5 | 8 | 5 | 1 | 29 | 18 |
| Bunbury | 15 | 9 | 5 | 2 | 38 | 32 |
| Bunbury | 50 | 19 | 12 | 4 | 73 | 55 |

## Most frequently recorded months at 50 km

Numbers in parentheses count observations pooled across all years. Ties are shown. A peak can reflect a single event, prolific observer, search effort, access or weather. It does not establish a breeding season or a 2027 forecast.

| Campus | Salticidae | Maratus | Slime moulds | Agaricomycetes |
| --- | --- | --- | --- | --- |
| Maryborough | Jan (109) | Sep (33) | Apr (6) | Mar (101) |
| Launceston | Nov (39) | Nov (21) | Oct (138) | May/Jun (407) |
| Mildura | Sep (54) | Sep (25) | Oct/Dec (3) | Jul (60) |
| Bendigo | Oct (57) | Oct (42) | Jul (9) | Jul (402) |
| Bunbury | Oct (39) | Oct (33) | Jul (6) | Jun (89) |

## How to audit this

1. [Initial public run](https://github.com/Themoojuice/Psychiatry_program_project/actions/runs/48984787511) used the approximate coordinates in each dossier. The iNaturalist observations API returned total_results for species_counts and observers with research grade and verifiable filters. Radii are cumulative. The observer density uses the entire disk, including water and inaccessible land. Compare like radii cautiously.
2. [The monthly run](https://github.com/Themoojuice/Psychiatry_program_project/actions/runs/48985487629) checked active IDs 48139, 53600, 47684 and 50814. It used observed month, both 15 and 50 km, all years and the same quality filters. The CSV holds all 40 histograms.
3. The initial Atlas of Living Australia class query for Myxomycetes returned zero throughout. The Atlas name index and occurrence facets for *Physarum* place that genus under **Myxogastrea**. The [corrected run](https://github.com/Themoojuice/Psychiatry_program_project/actions/runs/48985972308) replaces all 15 of those invalid zeroes with class:Myxogastrea occurrences. The portals can have different taxonomic boundaries and share records. Never add totals or count them as independent confirmation.
4. No habitat-based Discovery Opportunity Index or job score is assigned. Verify land cover, habitat diversity and rarity, time and road access, private property, permits, flood or fire closures, housing and legal travel modes first. No individual observation coordinates are stored here.
