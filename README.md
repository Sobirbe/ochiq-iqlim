# Ochiq EcoAtlas

Renamed from **Ochiq Iqlim** on 23 December 2026; repository and site moved to `ochiq-ecoatlas` (GitHub redirects the old repository URL).

**Özbekiston tumanlari va hududlarining atrof-muhit va iqlimi**
**Ўзбекистон туманлари ва ҳудудларининг атроф-муҳити ва иқлими**
**Ózbekstan rayonları hám aymaqlarınıń qorshaǵan ortalıǵı hám klimatı**
**Окружающая среда и климат районов и регионов Узбекистана**
**Environment and climate of Uzbekistan's districts and regions**

A dedicated environmental and climate observatory for the districts and
regions of Uzbekistan: water and the Aral Sea, land and vegetation, air
(including PM2.5 as an ecological indicator), drought and dust — at district and region level, in five languages, with
every figure carrying its source, year and honest geography.

Sister site to [Ochiq Tuman](https://sobirbe.github.io/ochiq-tuman/)
(district data observatory) and Ochiq Mahalla. Scope (narrowed
2026-12-26): **ecological indicators only** (see `scope_class` in
the registry: 70 ecological, 5 allowed context) **and allowed
context only: temperature, population, territory area**. All
pressure/resource series, water withdrawal and Plate XII solar/wind
were removed from the site that day (files retained in the
repository, not deployed). Temperature is allowed context (live
Open-Meteo tile, land-surface temperature always labelled "surface
temperature — not air temperature", CHELSA/ERA5 normals); PM2.5 is
included as ecological. Housing amenities (sewage/gas/hot
water/heating) and drinking-water provision are socio-economic and
live on Ochiq Tuman; their data files were deleted from this
repository on 2026-12-25.

Status: **version 1.1.0**, live at
https://sobirbe.github.io/ochiq-ecoatlas/ — 75 series (42 shown in a
district profile; 33 in the data centre / plates / Aral / region context
only), atlas plates I–XII, plus a Rankings page (best/worst 10 and full sortable ranking by indicator across 205 district groups). Version 0.9.4 (2026-12-26) removes per-indicator source names (period/year + unit beside figures; full citations once in Data About/Sources). Version 0.9.3 (2026-12-26) adds benchmark A+B: state/trend/confidence/freshness chips, why/how-to-read, independent disclaimer, compare tray, one-page printable district card and table twins with CSV for maps. Version 0.9.2 (2026-12-26) adds rankings; version 0.9.1 (2026-12-26) is a citations release: full citation/reference repetition is removed from every district, profile, plate, static and report page — each figure shows only its short source and period, linked to the full citation, licence and URLs rendered once in the Data page About/Sources section (`data.html#sources`, per series `data.html#src-<id>`); denominator and caveat notes stay visible beside the figures, and downloads retain the full attribution (registry, series JSON, `environment.csv`, evidence CSV, UNEP provenance). Version 0.9.0 is an optimisation release
(2026-12-26, "remove anything unnecessary"): 15 series removed from
the site (10 data-only per-crop shares, built-volume total, hydropower
plant count, three regional waste series), then all pressure series
removed by owner decision (21 more: cropland/built/emissions/
hydropower/solar/wind, water withdrawal, Plate XII; files retained in
the repository for provenance, not deployed — see `docs/GAPS.md`), static
district pages rebuilt with Douglas–Peucker-simplified locator paths
(166 MB → about 68 MB for 1,030 pages), data centre loads only the
registry, plates fetch in parallel, and hazards/Aqueduct use slim
runtime JSON (full files stay as downloads). The ecological core —
plates I–XII, analytical report, static pages, neighbour
interactivity, five languages — is preserved. Version 0.8.3 made
neighbouring districts
interactive everywhere the locator appears (static district pages,
profile, analytical report): hover, keyboard focus or a first touch tap
lifts and enlarges the neighbour, enlarges its label and shows a tooltip
with dated headlines (latest annual PM2.5, mean July temperature
1981–2010, population) and a visible Open link; click, Enter or a second
tap opens that district in the same language and context (static →
static, profile → profile, report → report). Version 0.8.2 added the
1,030 static district pages (206 × 5 languages). Version 0.8.1 adds an analytical ecological
report for every district and region (five languages, core argument
first, ecological only — context population/area/temperature only, no
socio-economic indicators; latest annual ACAG PM2.5 and the current
CAMS/Open-Meteo snapshot separate and dated; client-side print/PDF;
deep link `?soato=<code>&report=analytical`, Report button on profiles;
see [`docs/REPORT.md`](docs/REPORT.md)).
Plate IX (v0.6.0) publishes the five IMRS/HSE climate hazards as
hazard indices with one labelled exposure component (cropland share
in the precipitation-regime hazard); the full exposure/vulnerability
(baseline + SSP2-4.5/SSP5-8.5 where open data exists; SSP1-2.6 gap stated);
the full adaptation rating lives on Ochiq Tuman. Plates X–XII (v0.7.0,
renumbered 2026-12-26) add CHELSA January/July climate normals
1981–2010, G3P groundwater storage anomaly as national context (no
district values), and Köppen/ecoregion names. See
[`docs/CLIMATE_HAZARDS.md`](docs/CLIMATE_HAZARDS.md) and
[`docs/IMRS_PLATES_V07.md`](docs/IMRS_PLATES_V07.md). Nothing is announced.
Repository setup steps are in [`docs/REPO_SETUP.md`](docs/REPO_SETUP.md).

## What is registered

**Which registry is canonical?** `data/indicator_registry.json` is the canonical catalogue — every indicator, every status (carry-over, published, candidate, gap), with definitions and licences. `data/registry.json` is the published site view derived from it (carry-over + published only) that the front end renders. `data/water_phase1_hooks.json` is a repo-only integration-status record (not deployed since v0.9.0) and carries no values. If metadata conflict, the canonical catalogue wins; for values, the series/dataset files win. The checker asserts the three agree.

Every indicator carries its source, unit, spatial-support class, coverage,
licence, update path, status, and five-language labels and definitions
(Özbekça Latin, Ўзбекча Cyrillic, Qaraqalpaqsha, Русский, English).

- **6 ecological carry-over series** from Ochiq Tuman's environment
  theme (housing amenities, drinking-water provision, built-up share,
  pollutants and total withdrawal removed by the scope rule; three
  regional waste series removed in the v0.9.0 optimisation):
  vegetation cover and change, summer land-surface temperature
  (population-weighted) and climatic water deficit
  (district-aggregated grid); protected areas and forest area
  (regional context).
- **6 Phase 1 water series, published** (`docs/WATER.md`; drinking-water
  provision and water withdrawal were removed by the scope rule):
  ever-water share 1984–2024
  and permanent-water share 2022–2024 by district group (JRC Global Surface
  Water v1.5); baseline water stress score (WRI Aqueduct 4.0, modelled
  basin, allocated by area); two published Aral Sea
  area series kept separate (Kravtsova 2005; Chang et al. 2025) and the
  GSW Aral+delta window exposed-bed proxy (window, not sea-only).
- **Later candidates and documented gaps** with status: reservoir/lake
  change, water depletion/variability, irrigated area; groundwater and
  river flow are gaps.

Of the 75 published series, 42 appear in a district profile and 33 in
the data centre / plates / Aral / region context only. Almost all are
aggregated grid, modelled basin, representative-point, regional,
national or Aral-window context, labelled as such wherever they
appear; district-measured official series live mainly on Ochiq Tuman. Missing values stay missing, never zero; regional
and national values are never presented as district values.

## Documentation

- [`docs/ROADMAP.md`](docs/ROADMAP.md) — phases 0–8, from foundations and
  water/Aral to release.
- [`docs/METHODS.md`](docs/METHODS.md) — spatial-support classes, the
  admission test, scope decisions, licence/source-terms table.
- [`docs/GAPS.md`](docs/GAPS.md) — what is not published and why,
  including the air-temperature / PM2.5 exclusion.
- [`docs/ORTHOGRAPHY.md`](docs/ORTHOGRAPHY.md) — Uzbek Latin spelling
  (Law ZRU-1184: Ö/Ğ/Ş/Ç, tutuq ʼ), what was converted, the documented
  exceptions, and old+new search normalisation.
- [`docs/REPO_SETUP.md`](docs/REPO_SETUP.md) — exact manual steps to create
  the repository and enable GitHub Pages.
- [`version.json`](version.json) — version, counts, limitations.
- [`CITATION.cff`](CITATION.cff) — how to cite.

## Languages and limitations

Five languages from launch. Uzbek Latin uses the new orthography of
Law ZRU-1184 (Ö/Ğ/Ş/Ç, tutuq ʼ; see `docs/ORTHOGRAPHY.md`); search
accepts old and new spellings. Karakalpak labels and definitions are drafts
pending native review (the Karakalpak subtitle above included), and
Karakalpak district names are not yet sourced — they fall back to Uzbek
Latin and are never invented. District boundaries are candidate research
geometry (OpenStreetMap `admin_level=6` + HDX COD-AB gap assignment, an
ODbL derivative), not official boundaries; grid-aggregated series use 205
district groups with Namangan city + district combined.

## Licence

Code: MIT ([`LICENSE`](LICENSE)). Data compilation: CC BY 4.0 **with
carve-outs** — UNEP digitised tables are non-commercial educational
only, IMRS/CAREC transcribed notes are not licensed for reuse (and are
not deployed), Global Solar Atlas data carries its mandatory
dispute-resolution clause, boundary geometry is ODbL, and underlying
sources keep their own terms — see [`LICENSE-DATA.md`](LICENSE-DATA.md) and the per-indicator `licence`
field in the registry. Cite the project as in `CITATION.cff`, and cite the
underlying source of each figure by its short source and period
(full citation, licence and URLs once in the Data page
About/Sources section and in the registry downloads).

Corrections via GitHub issues.
