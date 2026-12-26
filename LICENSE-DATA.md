# Data licence — Ochiq EcoAtlas

The Ochiq EcoAtlas **data compilation** — the indicator registry, codebook,
derived tables, documentation and the selection/arrangement of published
tables — is licensed under the **Creative Commons Attribution 4.0
International (CC BY 4.0)** licence:
https://creativecommons.org/licenses/by/4.0/

Attribution: cite **"Ochiq EcoAtlas project (2026), Ochiq EcoAtlas — Environment
and climate of Uzbekistan's districts and regions, version 1.1.0"** with
the site/repository URL, and cite the underlying source of each figure
by its short source and period as shown beside the figure. The full
citation, licence and source URLs for every series are given once in
the Data page About/Sources section (`data.html#sources`) and in the
registry downloads; downloaded files (registry, series JSON,
`environment.csv`, evidence CSV, UNEP `provenance.json`) retain the
full attribution. Short credits in the site footer (UNEP (2025),
Open-Meteo/Copernicus CC BY 4.0, OpenStreetMap + HDX ODbL boundaries)
link to that section; the carve-outs below are unchanged.

## The CC BY / ODbL boundary

Two different licences sit side by side in this project, and the boundary
between them matters:

- **CC BY 4.0** covers the compilation named above and the indicator
  values derived from CC BY / open sources, as documented per indicator in
  the registry `licence` field. Reuse with attribution; no share-alike.
- **ODbL 1.0** covers the **boundary database**: district boundary GeoJSON
  is a derivative database of OpenStreetMap under the Open Database
  License, with HDX COD-AB (CC BY-IGO) gap-assignment components. Anyone
  redistributing the boundary geometry, or a derivative database of it,
  must attribute OpenStreetMap contributors and license the derivative
  database under ODbL. Aggregating indicator values over the boundaries
  does not make those values ODbL — the values keep the licence recorded
  in the registry — but the geometry itself, and district area derived
  directly from it, carry the ODbL terms. The boundaries are candidate
  research geometry, not official boundaries.
- **SPEIbase drought data (Phase 4)** is also ODbL. That layer is kept
  isolated and separable in downloads so its share-alike terms do not
  attach to the CC BY compilation around it.

## Carve-outs — NOT covered by the CC BY compilation licence

- **UNEP digitised tables** (`data/atlas/*.csv`, 15 tables from UNEP
  *Atlas of Environmental Change — Republic of Uzbekistan*, 2025):
  reproduced for **non-commercial educational purposes with
  acknowledgement** under the UNEP licence terms. Commercial use
  requires UNEP permission; stock photographs are excluded and none
  are reproduced. These tables are **not** CC BY 4.0 and must not be
  relicensed as such. Attribution: "Source: UNEP (2025) Atlas of
  Environmental Change — Republic of Uzbekistan."
- **IMRS/HSE Atlas (2026) and CAREC material**: the book states no
  reuse licence, and transcription with attribution is not a licence.
  EcoAtlas cites its structure and publishes only licence-clear
  recomputed data. The transcribed working notes in this repository
  (`docs/IMRS_ATLAS_PAGES.md`, `docs/IMRS_HSE_ATLAS_SOURCES.md`,
  `docs/IMRS_DOWNLOAD_2026-12-24.md`, `docs/ECOATLAS_SOURCE.md`) are
  **internal research notes: not deployed to the website (deploy
  allowlist, `scripts/stage_site.py`), not licensed for reuse**, and
  no rights are granted in the underlying book text/tables.
- **Global Solar Atlas** (solar PVOUT/GHI point values; removed
  from the site 2026-12-26, files retained in the repository only):
  CC BY 4.0
  **with the mandatory and binding addition** in the GSA terms of use
  (https://globalsolaratlas.info/support/terms-of-use): disputes
  under the licence that cannot be settled amicably are submitted to
  mediation under the WIPO Mediation Rules, and if unresolved within
  45 days to final binding arbitration under UNCITRAL rules at the
  licensor's seat. Requested citation: "Data obtained from the Global
  Solar Atlas, a free web-based application developed and operated by
  Solargis s.r.o. on behalf of the World Bank Group, utilizing
  Solargis data, with funding provided by ESMAP.
  https://globalsolaratlas.info" No endorsement by Solargis, the
  World Bank Group or ESMAP is implied.
- **Open-Meteo** (live temperature tile; ERA5/CAMS/CMIP6 series via
  its APIs): data CC BY 4.0 with Copernicus/ECMWF attribution; credit
  link https://open-meteo.com/ is shown on the site. Free-API
  non-commercial terms apply to the API service.

## Underlying-source terms

No licence is claimed over third-party data beyond the compilation rights
above. Per source (the registry `licence` field for a specific indicator
wins over this summary):

- **SIAT / stat.uz** official aggregate statistics: reusable with
  attribution; series reproduced unmodified except documented
  placeholder-year exclusions.
- **Ochiq Mahalla** compilation layers: CC BY 4.0. Underneath them:
  Copernicus Sentinel data free with attribution; Landsat / NASA open;
  GHSL open with attribution; TerraClimate CC0/CC BY depending on version
  (the version used is recorded in the registry).
- **JRC Global Surface Water**: free, no restriction; cite EC JRC/Google.
- **WRI Aqueduct 4.0**: CC BY 4.0, attribution required; basin-level
  modelled values must keep their modelled label.
- **ESA WorldCover**: CC BY 4.0 (2020/2021 editions).
- **CAMS/ERA5/CMIP6 via Open-Meteo**: see carve-out above; CAMS and
  ERA5 are Copernicus/ECMWF data under CC BY 4.0.
- **Trends.Earth SDG 15.3.1, Wang et al. soil salinity, ISRIC
  SoilGrids, GLOBIO4 MSA, Hansen Global Forest Change, ACAG PM2.5**:
  CC BY 4.0 each, as recorded per indicator in the registry (ACAG
  exact citation/DOI still unverified).
- **NASA LHASA landslide susceptibility**: NASA open data, cite NASA.
- **EDGAR** (Phase 5): EU reuse with attribution; current terms to be
  re-verified at build time before publication.
- **NASA FIRMS / Black Marble / MODIS**: NASA open science; FIRMS API key
  required for API access.
- **WDPA** protected-area polygons: redistribution terms not yet verified
  — no WDPA-derived district values are published until they are.
- **Uzhydromet** station data (air quality, climate normals, river
  gauges): no reuse terms published — not used; documented as a gap in
  `docs/GAPS.md` pending negotiation.

Code is MIT-licensed; see `LICENSE`. Methods and the full source-terms
table are in `docs/METHODS.md`.
