# Upstream verification — representative observations (v1.1 P0-4)

Independent verification pass, 2026-12-26. Scope: six representative
indicators. Method: registry/docs record → public-access check of the
upstream dataset (web search / page fetch only, no live browser, no
raster re-download) → aggregate/plausibility comparison against values
computed here from the site's own `data/*.json` series files (205 mapped
groups; Namangan city + district combined; candidate OSM/HDX boundaries,
not official) → internal consistency checks (coverage, ranges,
zero/missing, duplicates, cross-file agreement) where the upstream
raster could not be re-aggregated in this pass.

**What this is not:** no upstream raster was re-downloaded and
re-aggregated over district boundaries in this pass. District-level
values are therefore *not* independently reproduced; what is verified
is (a) the upstream dataset exists, is publicly accessible, and matches
the registry's source/licence/period description, and (b) national
aggregates implied by the site series are plausible against published
upstream/national totals, within stated tolerances. Where that fails or
cannot be tested, it is said plainly.

Tolerances used for aggregate plausibility (judgement, stated in
advance of the verdicts): PM2.5 national population-weighted mean
±3 µg/m³ / ±10%; permanent-water national area ±15%; salinity national
share — order-of-magnitude only (no like-for-like published total);
land-degradation share vs official UNCCD figure ±5 pp (like-for-like
only if definition matches); water-stress country score ±0.5 on 0–5
(aggregation-dependent); MSA — range/plausibility vs global mean only
(no published Uzbekistan total found).

Note on naming: the task named `water_surface_water_permanent_share`;
the registry/series id is `surface_water_permanent_share`
(series file `data/water_surface_water_permanent_share.json`).

## Summary table

| Indicator | Upstream URL | Access status | Method / intersection | Tolerance | Discrepancy | Verdict |
|---|---|---|---|---|---|---|
| `pm25_exposure_population_weighted` | Registry `source_urls: []` (gap). Upstream: ACAG SatPM, Washington University in St. Louis; country series via Our World in Data (archive.ourworldindata.org grapher `outdoor-air-pollution-exposure`) | Public, no login (OWID country data; ACAG product CC BY 4.0 per secondary records). Exact ACAG version/DOI not in registry — unverified | Site district values population-weighted nationally (year-matched `population_context`, Namangan combined) vs published Uzbekistan population-weighted mean | ±3 µg/m³ / ±10% | 2024: site 29.2 vs OWID/SatPM 30.0 µg/m³ (−0.8, −2.7%). 2023: site 32.2 vs OWID 31.1 (+1.1) and vs World Bank WDI/GBD 32.77 (−0.6). 2020 site spike (36.6) has no counterpart in WDI (32.4) — see §1 | **Pass (plausibility)**, with 2020-spike and version/DOI caveats |
| `surface_water_permanent_share` | https://global-surface-water.appspot.com/download (registry URL, confirmed live) | Public, no login; 10°×10° GeoTIFF tiles / Python script / GEE. Copernicus free without restriction; cite Pekel et al. 2016, "Source: EC JRC/Google" | Site shares × district area vs published Uzbekistan water area; series JSON vs `data/gsw_district_surface_water.csv` cell-for-cell | ±15% national area | Site implied permanent water 7,750 km² (1.73% of territory) vs published total water area ≈8,053 km² / 1.8% (Water 2020) — −3.8%. CIA 22,000 km² includes historical Aral extent, not comparable. CSV↔JSON mismatches: 0/205 | **Pass** |
| `soil_salinity_share_ece_gt4` | Registry `source_urls: []` (gap); licence field gives Zenodo DOI 10.5281/zenodo.16430116 → https://zenodo.org/records/16430116 | Public, open dataset, no login; ECe_2024.tif 495.3 MB (record total 38.4 GB), 1 km, scale 0.001, NoData 4.2949673e+09, CC BY 4.0 | No like-for-like published national ECe>4 total; order-of-magnitude vs salt-affected inventories; internal checks only for districts | Order-of-magnitude | Site area-weighted 17.9% of territory ≈8.01 M ha ECe>4. Published: 21.507 M ha salt-affected soils (any degree, incl. deep profile), ~10 M ha highly salinised at 100–200 cm, 2.12 M ha saline *irrigated* land = 49.1% of irrigated area (2020). Site figure sits between irrigated-only and all-soils inventories — plausible, not confirmed. 125/203 districts exactly 0.00; 2 missing (Tashkent city districts) | **Plausible, not independently re-verified**; zero/missing handling needs a note |
| `land_degradation_share_sdg1531` | Registry `source_urls: []` (gap); licence field gives Zenodo DOI 10.5281/zenodo.17514520 → https://zenodo.org/records/17514520 | Public, no login; COGs 3.8–8.2 GB per LPD variant (19.8 GB record), CC BY 4.0. Also GCS/GEE (GEE needs account) | Site area-weighted share vs UNCCD-reported Uzbekistan degraded share; band identification from Zenodo record | ±5 pp if like-for-like | Site 41.2% (area-weighted; median district 38.0%) vs UNCCD-reported 26% (down from 30%, reported to 2019/2023 dashboard) — **+15.2 pp, outside tolerance**. Registry period "2008-2023 window" = Band 10 (change over window), *not* Band 14 status-vs-baseline, and LPD variant (Trends.Earth / FAO-WOCAT / JRC) is not recorded — so the comparison is not like-for-like and the gap is explainable, but the site value must never be read as the official SDG 15.3.1 figure | **Fail vs official comparator; internal consistency pass.** Labelling/definition fix required (see §4) |
| `baseline_water_stress` | https://www.wri.org/data/aqueduct-global-maps-40-data (registry URL, confirmed live) | Public, no login; Aqueduct 4.0 download (zip ≈262 MB per docs/WATER.md), CC BY 4.0 | Site district scores aggregated several ways vs published Aqueduct country score for Uzbekistan; series JSON vs `data/aqueduct_district_water_stress.csv` | ±0.5 on 0–5 | Country score 3.6 (Aqueduct 4.0, 1979–2019 baseline, via secondary publication of WRI rankings; older Aqueduct vintage 3.82). Site: median district 3.34, unweighted mean 3.52, population-weighted 3.44, area-weighted 4.03 — all within 0.43 of 3.6; spread is aggregation choice, not error. CSV↔JSON mismatches: 0/205. Dominant category extremely high (>80%) in 100/205 districts | **Pass** |
| `biodiversity_intactness_msa` | Registry `source_urls: []` (gap). Upstream: https://www.globio.info/globio-data-downloads | Public, no login; Schipper et al. (2020) 2015 MSA overall/plants/birds-&-mammals GeoTIFFs, 10 arcsec (~300 m), CC BY 4.0; overall MSA raster ~6 GB | No published Uzbekistan MSA total found; plausibility vs published global area-weighted mean MSA 0.56 (2015, Schipper et al. 2020); internal checks | Range/plausibility only | Site area-weighted mean 0.42, median district 0.281, range 0.241–0.797. Below global 0.56 — expected for a heavily irrigated/arid country; high values only in large desert districts (Uchkuduk 0.797, Muynak 0.718, Tomdy 0.624). Which MSA variant (overall vs plants vs vertebrates) was aggregated is **not recorded** in the registry — reproducibility gap | **Plausible, not independently re-verified**; variant must be recorded |

## Site values computed in this pass (from series files)

Weights: `data/series/district_area_context.json` (205 groups,
Σ 447,572 km²) and `data/series/population_context.json` (year-matched;
Namangan combined code split summed; some city districts have no
population before 2023, so pre-2023 population-weighted means exclude
them — 13 groups in 2015 falling to 0 in 2023–2024).

| Indicator | n / missing / zero | Min | Median | Mean (unweighted) | Area-wtd | Pop-wtd | Max |
|---|---|---|---|---|---|---|---|
| PM2.5 2024 (µg/m³) | 205 / 0 / 0 | 15.51 | 26.36 | 27.89 | 20.51 | 29.2 | 62.92 (Termiz city) |
| PM2.5 2015–2024 pop-wtd by year | 205 each year | — | — | — | — | 28.0, 31.2, 32.0, 31.5, 31.4, 36.6, 35.2, 29.4, 32.2, 29.2 | — |
| Permanent water 2022–2024 (% district area) | 205 / 0 / 7 true zeros; 46 positive <0.05% | 0 | 0.284 | 1.10 | 1.73 | 0.79 | 22.45 (Farish) |
| Salinity ECe>4 2024 (% area) | 203 / 2 / 125 zeros | 0 | 0 | 6.48 | 17.91 | 4.46 | 94.01 (Chimbay) |
| Land degradation 2008–2023 (% land) | 205 / 0 / 0 | 5.78 (Beruniy) | 37.98 | 43.72 | 41.24 | 46.16 | 99.06 (Yunusabad, Tashkent) |
| Baseline water stress (0–5) | 205 / 0 / 2 zeros | 0 | 3.34 | 3.52 | 4.03 | 3.44 | 5.00 (35 districts at cap) |
| MSA 2015 (0–1) | 205 / 0 / 0 | 0.241 | 0.281 | 0.292 | 0.420 | 0.286 | 0.797 (Uchkuduk) |

Internal checks run for all six: code count = 205 groups in every file;
no duplicate codes (JSON object keys, and CSV row counts 205 where a CSV
exists); every value array length matches the declared years; all
values inside the physical range (shares 0–100, MSA 0–1, stress 0–5,
PM2.5 > 0); missing is `null`, never zero-filled (salinity 2 nulls are
the only missing cells in the six). Distinct values: PM2.5 2024 201/205,
permanent water 197/205, salinity 74/203 (125 exact zeros), degradation
203/205, water stress 124/205 (basin sharing — expected: 23 districts
share one basin score, 35 at the 5.0 cap), MSA 168/205.

## Per-indicator record

### 1. `pm25_exposure_population_weighted`

Registry: source "ACAG satellite PM2.5 population-weighted exposure,
modelled; via Ochiq Mahalla"; `source_urls: []`; licence "CC BY 4.0
(ACAG …, Washington University in St. Louis, via Ochiq Mahalla; exact
citation/DOI unverified)"; period 2015–2024 modelled; spatial support
district-aggregated grid; aggregation recorded as area-weighted with
population weighting (the two fields conflict — the values are
population-weighted exposure per district). docs/METHODS.md: included
as ecological by 2026-12-24 decision, never spliced with current
modelled PM2.5.

Upstream access: ACAG SatPM is public; the country-level
population-weighted series is republished by Our World in Data
(SatPM, ACAG, 2026 release; 1998–2024). Uzbekistan: 30.0 µg/m³ in 2024,
31.1 in 2023. Independent comparator: World Bank WDI
EN.ATM.PM25.MC.M3 (GBD 2023): 32.77 in 2023, 32.86 in 2022, 34.2 in
2021, 32.39 in 2020.

Discrepancy: 2024 site 29.2 vs 30.0 (−2.7%, pass); 2023 site 32.2 vs
31.1 OWID / 32.77 WDI (pass). **2020–2021 site values (36.6, 35.2) sit
~4 µg/m³ above WDI (32.4, 34.2)** and the district file shows abrupt
2019→2020 jumps up to +69% (largest in Syrdarya-region districts,
e.g. 42.86→72.35). That pattern is in the upstream product as ingested
(or in the Ochiq Mahalla aggregation of it); it is not corroborated by
the GBD/WDI series. It should be flagged wherever a 2015–2024 trend is
shown, and the ACAG version (e.g. V6.GL.03) recorded — currently
unverifiable from the registry. All 205 districts exceed the WHO
5 µg/m³ guideline in 2024; 39 exceed 35 µg/m³. Not re-verified:
district-level re-aggregation from the ACAG grid (version unknown).

### 2. `surface_water_permanent_share`

Registry: EC JRC/Google Global Surface Water v1.5, seasonality epoch
2022–2024, ~30 m; source URL the GSW download page (confirmed: v1.5
1984–2024 available, seasonality/monthly/yearly assets cover 2022–2024
only, Landsat Collection 2 for that epoch, Copernicus free without
restriction, cite Pekel et al. 2016). docs/WATER.md method:
pixel-centre zonal statistics, spherical pixel areas, shares over
rasterised district area, no-data share reported; permanent =
seasonality 12 months.

Checks: series JSON matches `gsw_district_surface_water.csv`
`seasonality_permanent12_share_pct` for all 205 groups (0 mismatches);
permanent ≤ any-seasonality ≤ ever-water in every district; no-data
share 0.0% everywhere; rasterised area Σ 446,924 km² vs boundary area
447,572 km² (−0.14%, rasterisation). National permanent water
7,750 km² (1.73%); any-month 2022–2024 water 13,501 km²; ever-water
1984–2024 44,838 km². Against published total water area ≈8,053 km²
(1.8% of territory, Water 2020, 12, 2101): −3.8%, pass. The CIA
World Factbook 22,000 km² water figure is a legacy extent including
the historical Aral and is not a valid comparator for 2022–2024
permanent water — do not use it. Spot values in docs/WATER.md
(Nukus 1.65%, Zangiota 1.37%, Qamashi 0.63% permanent) are consistent
with the series file's magnitude ordering. Not re-verified: tile-level
re-aggregation (~640 MB of tiles per docs/WATER.md; not re-downloaded
in this pass).

### 3. `soil_salinity_share_ece_gt4`

Registry: "Wang et al. soil salinity maps", 2024 modelled, CC BY 4.0,
Zenodo 10.5281/zenodo.16430116 v2.0; `source_urls: []`. Upstream record
confirmed open: Wang, Tiantian (2025), *Improved global soil salinity
and sodicity mapping from 1980 to 2024…*, Version 2.0, 1 km GeoTIFFs
1980–2024, ECe_2024.tif 495.3 MB, scale factor 0.001, NoData
4.2949673e+09. The record states **no soil depth, no uncertainty
layer, and links no paper** — the registry should carry that
limitation; "2024 modelled" alone overstates what is known about the
estimate.

Plausibility: site area-weighted 17.9% ≈ 8.01 M ha with ECe>4 dS/m
over all land. Published inventories measure different things:
21.507 M ha salt-affected soils in total (~10 M ha highly salinised in
the 100–200 cm profile); saline *irrigated* land 2.124 M ha = 49.1% of
irrigated area in 2020 (Soil and Agrochemical Research Institute via
Umarov et al. 2025), with regional irrigated shares Karakalpakstan
73.6%, Syrdarya 79.6%, Khorezm 73%. The site's highest district shares
are in Karakalpakstan (Chimbay 94.0%, and 79–81% in three neighbouring
districts), which matches the known geography. The national total is
the right order of magnitude; it cannot be confirmed without
re-aggregating ECe_2024.tif (495 MB, not downloaded in this pass).

Internal flags: 125 of 203 districts are exactly 0.00% — that is a
model/threshold artefact (or rounding below 0.005%), not measured
absence of saline soil, and the median district is 0. The two missing
districts are Shaykhantakhur and Yakkasaray (Tashkent city) —
consistent with an urban/no-soil mask, but the reason is not recorded
in the registry. Both need a documented note; missing ≠ zero is
preserved in the file itself.

### 4. `land_degradation_share_sdg1531`

Registry: Trends.Earth SDG 15.3.1, 2008–2023 window, modelled default
data, not official UNCCD reporting, CC BY 4.0, Zenodo
10.5281/zenodo.17514520 v1.2; `source_urls: []`. Upstream record
confirmed: v1.2 (2025-11-03), three LPD variants (Trends.Earth
7.8 GB, FAO-WOCAT 8.2 GB, JRC 3.8 GB COGs), Band 10 = SDG 15.3.1 for
2008–2023 (degradation −1 / no change 0 / improvement 1), Band 14 =
status in 2023 vs 2000–2015 baseline. **Which LPD variant and which
band were aggregated, and what denominator (all land vs valid pixels
only), is not recorded in the registry** — the single biggest
reproducibility gap in this sample.

Discrepancy: site area-weighted 41.2% degraded vs Uzbekistan's
UNCCD-reported figure of 26% (down from 30%; UNCCD Data Dashboard,
Nov 2023, compiled from national reporting). +15.2 pp is outside any
reasonable tolerance *if* the definitions matched. They do not: a
2008–2023 change-window share (Band 10) is not the status-vs-baseline
share (Band 14 / official reporting), and default global data are not
national reporting. So this is a definition/labelling failure risk,
not proven data error — but a user comparing the site's 41% with the
official 26% will read it as error unless the label says, in plain
language, "share degraded during 2008–2023 in Trends.Earth default
data; not the official SDG 15.3.1 status figure (26%)". Internal
pattern also needs that caution: the five highest shares (95–99%) are
small Tashkent city districts (Yunusabad 99.06%), where land-cover
transition to built-up counts as degradation in the sub-indicator
logic — technically consistent with the method, easily misread.
Not re-verified: re-aggregation from the multi-GB COG (variant
unknown, so not even reproducible in principle from the registry
alone).

### 5. `baseline_water_stress`

Registry: WRI Aqueduct 4.0 baseline annual, HydroBASINS level 6,
modelled 1979–2019 (PCR-GLOBWB 2), score 0–5, CC BY 4.0, source URL
the WRI Aqueduct 4.0 data page (confirmed live; Aqueduct itself warns
it is a prioritisation tool, not validated measurement).
docs/WATER.md method: area-weighted basin→district allocation,
`bws_raw` sentinel handling (9999 cap, −9999 no-data excluded from raw
means), districts not ranked.

Checks: series JSON matches `aqueduct_district_water_stress.csv`
`bws_score_area_weighted` for all 205 groups (0 mismatches); basin
coverage 100% for every district; up to 35 basins intersect one
district; 17 districts contain capped (9999) area; dominant-category
counts reproduce docs/WATER.md exactly (extremely high 100,
medium-high 65, low 23, low-medium 12, arid/low-use 4, high 1;
median 3.34). Against the published Aqueduct 4.0 country score for
Uzbekistan of 3.6 (1979–2019 baseline; secondary publications of the
WRI country rankings — the WRI page itself does not print the country
table in fetched text): site aggregations span 3.34–4.03 depending on
weighting, all within ±0.5. Pass. Minor internal oddity: Uchtepa and
Almazar (Tashkent) score exactly 0.00 with raw ratio 0.0355 and
dominant category "Low (<10%)", while Shaykhantakhur at raw 0.0362
scores 0.006 — a basin-level score floor/clip, harmless at reporting
precision but worth a footnote if zeros are ever queried. Not
re-verified: re-intersection from the Aqueduct geodatabase
(~262 MB zip, not re-downloaded in this pass).

### 6. `biodiversity_intactness_msa`

Registry: GLOBIO mean species abundance 2015 modelled, not observed
richness; GLOBIO4 (Schipper et al. 2020); CC BY 4.0; `source_urls: []`.
Upstream confirmed: globio.info downloads page offers Schipper et al.
(2020) 2015 MSA overall / plants / birds-&-mammals GeoTIFFs at
10 arcsec (~300 m), CC BY 4.0, overall raster ~6 GB. Published global
area-weighted mean MSA for 2015 is 0.56 (Schipper et al. 2020, Global
Change Biology 26:760–771).

Plausibility: site area-weighted 0.420, median district 0.281, range
0.241–0.797, no zeros/missing, 168 distinct values. The area-weighted
mean is pulled up by very large desert districts (Uchkuduk 47,597 km²
at 0.797; Muynak 37,705 km² at 0.718; Tomdy 41,411 km² at 0.624) while
the typical (median) district — mostly irrigated/settled — sits at
0.28. Both are plausible for Uzbekistan against a 0.56 global mean;
neither can be confirmed without the ~6 GB raster. **Gap: the
registry does not say whether overall, plant, or vertebrate MSA was
aggregated** — these differ materially, and the choice must be
recorded for the series to be reproducible.

## Cross-cutting findings

1. **Empty `source_urls` for 4 of 6** (PM2.5, salinity, degradation,
   MSA). For salinity/degradation the DOI is buried in the licence
   string; for PM2.5/MSA there is no resolvable upstream link at all.
   Every registry entry should carry the canonical upstream URL
   (Zenodo record, GLOBIO downloads, ACAG product page).
2. **Unrecorded variant/band choices** block reproducibility for
   degradation (LPD variant, band, denominator) and MSA (taxonomic
   variant), and version for PM2.5 (ACAG release). These are metadata
   fixes, not data fixes.
3. **Definition-vs-official risk is concentrated in degradation**
   (41.2% site vs 26% official). Registry already says "not official
   UNCCD reporting"; the on-site label/note needs the plain-language
   version of that distinction.
4. **Exact zeros need semantics**: salinity 125 exact zeros and
   water-stress 2 exact zeros are artefacts of model/threshold, not
   measurements. Missing ≠ zero is honoured in the files; zero ≠
   "none" should be stated where zeros are displayed.
5. No evidence of fabrication, zero-filling, unit mixing, or
   coverage inflation in this sample: coverage claims in the registry
   (205/205, salinity 203/205, PM2.5 2,050 observations) reproduce
   exactly from the series files, and both CSV-backed series match
   their JSON cell-for-cell.

## What was not done

- No upstream raster/geodatabase was re-downloaded or re-aggregated
  (sizes: GSW tiles ~640 MB, ECe_2024.tif 495 MB, Trends.Earth COG
  3.8–8.2 GB, GLOBIO MSA ~6 GB, Aqueduct zip ~262 MB, ACAG grid
  version unknown). District values are verified for internal
  consistency and national-aggregate plausibility only.
- No live-browser check of the deployed site was made in this pass;
  values were computed from the local repo series files, which are
  the source of the deployed data.
- Upstream access was checked by search/page fetch on 2026-12-26;
  download endpoints themselves were not exercised.
