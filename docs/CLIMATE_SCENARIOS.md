# Climate data and scenarios — audit

What climate-related data EcoAtlas publishes, what kind of thing each
family is (observation, reanalysis, normal, modelled baseline,
historical simulation, projection, live weather), and what is not
known or not published. Audited from `data/registry.json` (75 series),
`data/climate_hazards.json`, `docs/CLIMATE_HAZARDS.md`,
`docs/IMRS_PLATES_V07.md`, `docs/GAPS.md` and `docs/METHODS.md`.
Maintenance rules are in `docs/DATA_MAINTENANCE.md`; per-series
source/licence/checksum records are in `data/source_manifest.json`.

**Projections are not deterministic forecasts.** Every future value
here is a multi-decadal mean or class conditional on an emissions/
forcing scenario, a model ensemble, a reference period and a
downscaling/aggregation choice. It says nothing about the weather in
any particular future year, it carries model, scenario and internal-
variability uncertainty (mostly unpublished here — see below), and
district order on coarse grids is indicative, not a measured ranking.

## Kinds, kept separate

| Kind | What is published | What it is not |
|---|---|---|
| Station observations | **None.** No Uzhydromet station series or station normals are published (no open structured source / reuse terms — `docs/GAPS.md`). | ERA5/CHELSA/CAMS values must never be described as station measurements. |
| Satellite-derived surface observation | Summer land-surface temperature 2025 (Landsat, population-weighted, 177/205 district groups); Esri snow/ice land-cover share is a related surface class. | LST is **surface** temperature, not air temperature (see below). |
| Reanalysis | ERA5 annual point series 1991–2024 (air temperature, precipitation, FAO-56 ET₀) and soil moisture 2015–2024, via Open-Meteo. | Not observations; a modelled reconstruction at a representative point, not a district mean. |
| Climatological normals / baselines | CHELSA 1981–2010 January/July temperature and precipitation (district-area means); ERA5 1991–2020 precipitation and ET₀ normals (point); TerraClimate climatic water deficit 1991–2020 baseline; Köppen-Geiger 1991–2020 classes; Aqueduct 1979–2019 baselines. | Baselines differ and are never mixed, spliced or differenced against each other. |
| Modelled current/baseline fields | CAMS dust/AOD 2023–2025 annual point means; World Bank undefended flood hazard (2022 assessment, current climate); Aqueduct flood risk / baseline water stress; G3P groundwater storage anomaly (national context). | Not scenario projections; flood/dust/glacier hazard views have no SSP layer. |
| Historical model simulation | CMIP6 historical 1995–2014: HighResMIP precipitation extremes (point) and NEX-GDDP-CMIP6 annual precipitation (district-aggregated). | Simulated historical climate, not observed 1995–2014 weather; it is the reference for change calculations. |
| Scenario projections | NEX-GDDP-CMIP6 SSP2-4.5/SSP5-8.5 2041–2060 precipitation; HighResMIP RCP8.5-like 2031–2050 precipitation extremes; Köppen-Geiger SSP2-4.5 2041–2070; Plate IX hazard SSP views (precipitation and heat only). | Not forecasts, not observations, not the IMRS/HSE book's values (different ensemble/baseline/units). |
| Live weather | Browser-fetched Open-Meteo current temperature tile (district representative point) and report snapshot (current temperature, PM2.5, dust), credited and dated at view time. Unregistered: no stored series, no registry entry. | Never spliced with annual ERA5/CAMS/ACAG series; a failed fetch shows blank, not a stale value as current. |

## Family audit

"Unknown" below means not documented in the registry/docs audited —
it is recorded as a gap, not filled from general knowledge.

### CHELSA V2.1 normals, 1981–2010 (4 series, Plate X)

January/July temperature (°C) and precipitation (mm/month),
30 arc-second grid, district-area means over the 205 groups
(1 km equal-area aggregation per `docs/IMRS_PLATES_V07.md`), CC0.
Modelled/downscaled climatology, not station observation. It was
adopted after ERA5 January/July monthly normals hit the Open-Meteo
free-API daily limit on 2026-12-25; those ERA5 monthly normals remain
an optional gap. Ensemble: n/a. Downscaling method beyond
"modelled/downscaled": **unknown** in registry/docs. Uncertainty:
**not published**. No source URL in the registry (EnviDat DOI
10.16904/envidat.228 is in the source string); publisher unknown in
the source manifest.

### ERA5 reanalysis via Open-Meteo (7 series)

Copernicus C3S/ECMWF ERA5 (`models=era5`) through the Open-Meteo
Historical Weather API, 0.25° grid cell at each district's
representative point — point values, never district means.
Annual 1991–2024: mean air temperature (context), precipitation,
reference evapotranspiration ET₀ (FAO-56 derived, explicitly not ERA5
evaporation). Soil moisture 0–7 cm and 7–28 cm: 2015–2024 annual
means of hourly values. Normals 1991–2020: precipitation and ET₀
only — there is **no ERA5 temperature normal series** and no
January/July monthly normals. Ensemble member / data-assimilation
details: **unknown** in registry/docs. Uncertainty: **not
published**. The 1981–2010 CHELSA baseline and the 1991–2020 ERA5
normal baseline differ; the plate states this and they are never
differenced.

### TerraClimate climatic water deficit (1 series)

1991–2020 modelled water-balance baseline via Ochiq Mahalla,
district-aggregated. Not irrigation or drinking-water availability.
Resolution, model version and uncertainty: **unknown** in the
registry entry.

### CAMS modelled air/dust, 2023–2025 (4 series)

Copernicus CAMS global atmospheric composition model (~45 km) via
Open-Meteo Air Quality API at district representative points: aerosol
optical depth, dust concentration, days with daily-mean dust above
50 and 100 µg/m³ (descriptive cut-offs chosen for this batch, not
official dust-storm criteria). Annual means 2023–2025. Explicitly not
NASA MODIS dust-storm frequency (Earthdata-login-walled, not held)
and not station measurement. No scenario projection. Uncertainty:
**not published**; neighbouring districts share coarse grid cells.

### Summer land-surface temperature, 2025 (1 series)

Landsat summer LST (mean of pixel temporal medians via Ochiq
Mahalla), population-weighted, 177/205 groups pass the coverage gate,
the rest missing — never zero. **Air temperature and land-surface
temperature are different quantities and are never combined,
averaged, spliced or substituted**: air temperature here is ERA5
point annual means, CHELSA district-mean January/July normals and
the live Open-Meteo point tile; LST is a summer surface snapshot.
They differ in quantity, spatial support and period, and every
display labels LST "surface temperature — not air temperature".

### CMIP6 HighResMIP precipitation extremes via Open-Meteo (6 series)

7-model median daily precipitation extremes at district
representative points, bias-corrected/downscaled to ERA5-Land
~10 km: days >20 mm, maximum dry spell, Rx1day — historical
1995–2014 and 2031–2050 under **RCP8.5-like** forcing. It is
labelled RCP8.5-like, never SSP: there is no SSP2-4.5 or SSP1-2.6
counterpart in this family, and it is not NEX-GDDP. Model names:
**unknown** in registry/docs. Downscaling/bias-correction method
beyond the label: **unknown**. Ensemble spread/uncertainty: **not
published** (median only). Point values, not district means.
Documented context values: dry-spell lengthening +5.2 days median
and Rx1day +2.1 mm median by 2031–2050 (RCP8.5-like context in
Plate IX, not an SSP layer).

### NASA NEX-GDDP-CMIP6 precipitation (7 registry series + hazard inputs)

Ensemble-median monthly precipitation, 0.25° grid area-weighted to
district groups: historical 1995–2014 mean; SSP2-4.5 and SSP5-8.5
2041–2060 means; change in mm/year and % vs 1995–2014. Registry
instruction: modelled projection context, **do not rank districts**
on it. Additionally, `data/climate_hazards.json` (`nex_summer`, not
registered series) holds June–August precipitation totals and mean
monthly tasmax for historical/SSP2-4.5/SSP5-8.5 from the same product
(public AWS bucket, no login); documented hazard medians are summer
precipitation change −0.2 mm under both SSPs while annual totals
rise, and summer tasmax change +2.3 °C (SSP2-4.5) / +3.0 °C
(SSP5-8.5) for 2041–2060 vs 1995–2014. Ensemble size/model list:
**unknown** — the registry source string's "3-model median" sentence
refers to extremes and does not document the monthly ensemble-median
membership, so no ensemble size is asserted here. Downscaling is the
NEX-GDDP-CMIP6 product's own; method details beyond "downscaled
CMIP6, 0.25°": **unknown** in registry/docs. Spread/uncertainty:
**not published**.

### Köppen-Geiger climate classes, Beck et al. 2023 (4 series, Plate XII)

1 km maps (figshare 21789074 v2, CC BY 4.0): dominant (modal by
district area) class and its area share for 1991–2020 and for
**2041–2070 SSP2-4.5 only** — no SSP5-8.5 and no SSP1-2.6 class map
is published. CMIP6-constrained projection; the constraining models/
ensemble are **unknown** in registry/docs. Categorical context label
only (no rank/median in profiles). The two class series have no
source URL in the registry (the share series carry the DOIs);
publisher unknown in the source manifest. Karakalpak class names are
drafts pending native review.

### Plate IX hazard indices (`data/climate_hazards.json`, derived)

Five hazards (precipitation regime, glacier runoff, dust, extreme
precipitation/flood, heat), 0–100 equal-weight mean of component
percentile ranks across 205 groups; missing components renormalise,
never zero-fill; one labelled cropland-share exposure component sits
inside the precipitation index. Views: baseline/current, SSP2-4.5,
SSP5-8.5 — with SSP views **only** for precipitation regime and
heat, where open data exists. Glacier, dust and flood stay
baseline/current in every view and say so; no open district
glacier-runoff projection, scenario dust projection or SSP flood
layer is held. No warm-spell duration (WSDI) series is held; tasmax
change is the heat component. Coarse inputs (0.25° NEX, ~45 km CAMS)
are shared by neighbouring districts, so index order is indicative.
Uncertainty is therefore structural and stated, not quantified:
no confidence intervals are published for the indices or components.

### Flood and water-stress baselines (6 series)

World Bank Central Asia undefended fluvial flood hazard (2022
assessment, current climate): area share at 10/100/500-year return
periods and 100-year depth ≥1 m share. Return period is a modelled
exceedance frequency under current climate, not a scenario and not a
prediction for a named year. Resolution and hydrological model:
**unknown** in the registry entry. WRI Aqueduct 4.0 baseline water
stress and riverine flood risk use a 1979–2019 modelled basin
baseline, area-weighted to districts; districts are not ranked on
modelled-basin values.

## Scenario coverage and the SSP1-2.6 gap

| Scenario | NEX precip. 2041–2060 | NEX summer tasmax/pr (hazards) | HighResMIP extremes 2031–2050 | Köppen-Geiger 2041–2070 | Plate IX SSP views |
|---|---|---|---|---|---|
| Historical / baseline | 1995–2014 | 1995–2014 | 1995–2014 | 1991–2020 | baseline/current |
| SSP1-2.6 | **not published** | **not published** | — | **not published** | **not offered** |
| SSP2-4.5 | yes | yes | — (RCP8.5-like only) | yes | precip. + heat only |
| SSP5-8.5 | yes | yes | — (RCP8.5-like ≠ SSP5-8.5) | **not published** | precip. + heat only |
| RCP8.5-like | — | — | yes | — | context only, not an SSP view |

**SSP1-2.6 is not published anywhere on EcoAtlas**: no open ensemble
for it is held and the NEX-GDDP-CMIP6 ensemble-median product does
not carry it (verified 404 on 2026-12-25, `docs/CLIMATE_HAZARDS.md`).
The IMRS/HSE book publishes SSP1-2.6; EcoAtlas never interpolates it
from other scenarios, and the checker guards that the scenario
switch offers exactly baseline/SSP2-4.5/SSP5-8.5. Horizons also
differ by family (2031–2050, 2041–2060, 2041–2070) and reference
periods differ (1995–2014, 1991–2020, 1981–2010, 1979–2019): values
from different families are not directly comparable without stating
both.

## Difference from the IMRS/HSE Atlas book

Book: 5-model CMIP6, 2040–2059 vs 1981–2010, 195 units, full
hazard × exposure × vulnerability adaptation rating. EcoAtlas:
hazard only (plus the one labelled exposure component), 205 district
groups, NEX-GDDP-CMIP6 ensemble median 2041–2060 vs 1995–2014 and
HighResMIP 7-model median 2031–2050 vs 1995–2014 (RCP8.5-like). The
adaptation rating lives on Ochiq Tuman and is linked, not copied.
EcoAtlas values must not be cited as the book's hazard components.

## Uncertainty — what is and is not shown

Shown: kind labels (modelled/reanalysis/normal/projection/point),
reference periods and horizons, ensemble medians identified as
medians, coverage gates and missingness, baseline-mismatch warnings,
"do not rank" instructions on coarse fields, and gap notes where no
scenario exists. **Not shown / unknown:** ensemble spread or
percentiles for any projection, model lists (except "7-model"
HighResMIP), downscaling/bias-correction method detail, CHELSA/
TerraClimate/CAMS/flood-model uncertainty, and any confidence
interval. Until spread is published, a median change (e.g. tasmax
+2.3/+3.0 °C) must be read as the centre of an unshown distribution,
not as a precise district forecast.

## Outdated plate references found (reported, not edited)

Plates run I–XII; former Plate XII (solar/wind) was removed
2026-12-26 and former Plate XIII (climate zones/ecoregions) was
renumbered Plate XII. References to the *former* Plate XII solar/wind
in removal notes are intentional history. Two stale references to
the zones plate as "Plate XIII" remain, outside this task's files:

- `data/indicator_registry.json:8361` — Köppen-Geiger 1991–2020
  English definition: "Class names in five languages on Plate XIII".
- `scripts/integrate_v07_registry.py:159` and `:172` — the same
  Köppen-Geiger text and the RESOLVE ecoregion source string say
  "Plate XIII"; rerunning that script would reintroduce the stale
  numbering (the published `data/registry.json` ecoregion string
  already says Plate XII).

Also, `data/registry.json` `scope_rule` says "Plate XII were removed"
without the word "former", which now reads ambiguously against the
current Plate XII (climate zones). Fixing these is a registry/script
edit for the parent/owner; nothing was edited here.
