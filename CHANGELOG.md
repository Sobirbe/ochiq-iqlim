# Changelog — Ochiq EcoAtlas

## 1.1.0 — 2026-12-26

Scientific validation and production completion: hotspot
missing-data semantics (exceeded/assessed/unavailable/coverage per
geography; all-missing = No Data; incomplete coverage visually
distinct; none selected disables calculation); period-compatibility
modes separating contemporary conditions from historical structural
vulnerability; ranking tie precision unified across national/
regional ranks and top/bottom-ten boundaries with no overlapping
lists and rounded positives never conflated with true zeros;
spatial inference (seeded permutation Moran's I, Local Moran and
Gi* with Benjamini–Hochberg FDR, isolated geographies counted);
trend serial-dependence adjustment; inequality eligibility by
measurement scale; side-by-side year maps with identical fixed
classification; high-resolution PNG/SVG export with legend, period,
unit and attribution; upstream verification documented; scheduled
source-monitoring workflow proposed for owner application (not
merged). Ecology-only scope unchanged, no new indicators, no
composite index.

## 1.0.0 — 2026-12-26

Scientific, analytical, technical and visual upgrade (Phases 0–15,
see PROJECT_PROGRESS.md): adaptive indicator-aware formatting
(positive values never render as exact zero; `<0.01` below reporting
precision); registry-authoritative direction, precision, trend
eligibility, dataset type and multidimensional evidence quality
(separate from ranking eligibility); dynamic freshness; ranking
modes (condition / highest-lowest / improvement / deterioration)
with common comparable period, reporting-precision ties,
within-region ranks and CSV download; Theil–Sen + Mann–Kendall
trends with endpoint/relative/percentage-point distinction; map
year selector, fixed/quantile/equal-interval classification,
animation, region zoom, SVG download, full screen and shareable
URLs; national headlines with documented weighting; new Analysis
page (environmental inequality and population exposure, multi-
indicator hotspots without a composite index, Moran's I spatial
clustering, data-status table); source manifest, data dictionary
and geography crosswalk downloads; five-language quality pass and
accessibility improvements. Ecology-only scope unchanged: 75 series,
42 in district profile, 205 mapped groups / 206 units.

## 0.9.4 — 2026-12-26

No per-indicator source names: profile, plates, rankings, report,
static district pages, district card and table twins show
period/year + unit (with caveats/chips) only. One discreet Sources
link per page leads to the full citations once in Data
About/Sources; downloads keep full attribution; footer keeps only
minimal licence credits.


## 0.9.3 — 2026-12-26

Benchmark A+B: state/trend/confidence/freshness chips on district
indicator cards; why-we-measure/how-to-read microcopy per series;
independent-project disclaimer (not state/UNEP); compare tray
(district vs neighbour/region/national medians, up to two added
districts); one-page printable district ecological card; accessible
table twin with extremes, no-data count and CSV for landing and
plate maps. Ecological-only scope unchanged (75 series).

## 0.9.2 — 2026-12-26 (rankings)

- New Rankings page (`rankings.html`, nav + landing): best/worst
  districts by ecological indicator among the 205 boundary groups
  (206 units; Namangan city+district combined, population summed).
  Indicator selector (40 district-level numeric series), region
  filter with national ranks retained, top/bottom 10 (ties at the
  cut shown in full), full sortable table, choropleth with
  top/bottom map highlight and row-hover highlight, district click
  to profile, deep link `rankings.html?indicator=<id>&region=<code>`.
- Directionality: best/worst only for normative indicators
  (PM2.5, degradation, salinity, tree-cover loss, landslide and
  flood hazard, water deficit, land-surface temperature lower is
  better; vegetation, tree cover, soil carbon and biodiversity
  intactness higher is better). Climate/context/land-cover shares
  use highest/lowest. Regional/national/Aral context, modelled
  basin, coarse NEX, representative-point and categorical series
  are not ranked. Missing values excluded and counted, never
  zero; tied values share a competition rank. Short source +
  period beside the ranking; full citations stay in Data
  About/Sources. Five languages, latest Uzbek Latin.

## 0.9.1 — 2026-12-26 (citations)

- Full citation/reference repetition removed from every district,
  profile, plate, static district and analytical-report page. Each
  figure now shows only its short source (`source_short`, new
  registry field in both registries) and period, discreetly linked
  to `data.html#src-<id>`.
- Full citations moved to one place: the Data page About/Sources
  section (`data.html#about`, `data.html#sources`) — per series the
  full source, licence, source URLs and JSON download, plus the
  site-level entries for OpenStreetMap/HDX ODbL boundaries, the
  UNEP (2025) non-commercial educational acknowledgement, the
  IMRS/HSE Atlas (2026) structure and Open-Meteo (Copernicus/ECMWF,
  CC BY 4.0). The footer keeps only those short credits and a
  discreet Sources link.
- Denominator and caveat notes stay in place and are now visible
  beside the figure (geography badge, unit denominator, `note_key`
  caveats such as modelled point/basin, not-a-station, gross-loss
  artefact, Esri residual, Aral window), in five languages with the
  latest Uzbek Latin orthography.
- Downloads retain full attribution: `registry.json` now also
  carries `licence` and `source_urls` synced from the canonical
  registry; every series JSON carries
  `source_short`/`source`/`licence`/`source_urls`;
  `environment.csv` gained `source_short`/`source`/`licence`
  columns; the report evidence CSV keeps the full source; UNEP
  tables keep `data/atlas/provenance.json`. Licence-required
  attribution (UNEP acknowledgement, ODbL, CC BY/CC0 and the
  per-series licence text) is preserved in full in About/Sources
  and in the downloads — only on-page repetition was removed.
- Scope unchanged: ecological only, 75 series (42 in district
  profile, 33 elsewhere), plates I–XII, five languages.

## 0.9.0 — 2026-12-26 (optimisation and scope)

- Optimisation release: 15 series removed from the site, then all
  pressure/resource series, water withdrawal and Plate XII
  solar/wind removed by owner decision (111 → 96 → 75 series;
  files retained in the repository, not deployed; former Plate
  XIII zones renumbered XII).
- Static district pages rebuilt with Douglas–Peucker-simplified
  locator paths (1,030 pages, about 166 MB → 68 MB); data centre
  loads only the registry; plates fetch in parallel; hazards and
  Aqueduct use slim runtime JSON with the full files as downloads.

Earlier history is in `version.json`, `README.md` and `docs/`.
