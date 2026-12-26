# Ochiq EcoAtlas — v1.0 programme progress

Authoritative progress record for the scientific/analytical/technical/visual
upgrade to v1.0 (owner master prompt, 2026-12-26). Ecology-only scope;
context only temperature/population/territory; five languages; no author
credit; missing ≠ zero; Namangan combined preserved; Aral cross-border.

## Phase 0 — baseline (2026-12-26, verified)
- Baseline main SHA `9dbb6e05c7c5aed5bb502286b97cf9cdc32e4a4d` (PR #21 merge),
  live v0.9.4, https://sobirbe.github.io/ochiq-ecoatlas/ HTTP 200.
- 75 registered/on-site series, 42 district-profile, 33 elsewhere;
  205 mapped groups, 206 administrative units, 14 regions, 1,030 static pages.
- Themes: water 25, land 24, hazards 12, air 6, context 5, biodiversity 3.
- Spatial support: district grid 47, point 17, national 3, regional 2,
  modelled basin 2, feature polygon 2, Aral window 1, district measured 1.
- Rankable 49 in registry; rankings page universe 205 groups.
- `water_surface_water_permanent_share`: 205 obs, 7 true zeros,
  46 positive <0.05%, 0 missing — reproduces spec; 53 could render as 0
  under 1-dp rounding (Phase 1 defect).
- PM2.5 2024: 205 groups, 201 distinct raw, 142 distinct at 1 dp,
  min 15.51, max 62.92 µg/m³ — reproduces spec.
- Sizes: app.js 112,652 B; language.js 94,877 B; style.css 22,769 B;
  registry.json 122,275 B; boundaries.geojson 192,441 B; index.html 2,727 B.
- Recovery: revert the v1.0 PR merge commit on GitHub; redeploy via existing
  Pages workflow; verify version.json + live pages in five languages.
  Baseline regression values above are the checker reference.

## Phases
- [x] 0 Baseline and safeguards
- [x] 1 Numerical/statistical correctness
- [x] 2 Registry and geographical integrity
- [x] 3 Data quality and freshness
- [x] 4 Scientific ranking engine
- [x] 5 Historical and trend analysis
- [x] 6 Interactive map upgrade
- [x] 7 Homepage and district profile redesign
- [x] 8 Environmental inequality and exposure
- [x] 9 Environmental hotspots
- [x] 10 Language quality and accessibility
- [x] 11 Automated data maintenance
- [x] 12 Research data and reproducibility
- [x] 13 Advanced spatial analysis
- [x] 14 Climate scenarios
- [x] 15 Final validation and production release

Update this file at each verified milestone with commit/PR/live evidence.
Never mark v1.0 production-ready while critical correctness issues remain.

## v1.0.0 implementation (2026-12-26)
- Phase 1: shared adaptive formatter (`fmtNum`/`fmtInd`/`fmtChange`),
  registry reporting precision, `<0.01` below precision, true zero
  stays 0, missing —; `scripts/test_formatting.js` passes all locales.
- Phase 2: `scripts/enrich_registry.py` — direction, measurement/
  temporal type, dataset type, geography version, aggregation/
  weighting/denominator, precision, trend eligibility, comparability
  group, quality dimensions, limitations, scenario/reference period;
  unknown dates/versions null. Namangan combined preserved.
- Phase 3: multidimensional evidence quality (8 dimensions, separate
  from rankability; official ≠ high), dynamic dataset-type freshness,
  data-status table on Analysis page.
- Phase 4: ranking modes condition/extremes/improvement/deterioration,
  common comparable period + year selector, reporting-precision ties,
  national + within-region ranks, region/quality filters, CSV download,
  small-sample single-table guard, descriptive highest/lowest.
- Phase 5: endpoint vs trend; snapshot/endpoint/limited/exploratory/
  robust tiers; Theil–Sen + Mann–Kendall (tie-corrected; serial
  dependence not modelled — limitation), pp vs relative change,
  n/missing/median/IQR/min–max detail. No interpolation.
- Phase 6: map year selector, fixed (default)/quantile/equal-interval
  classification with breaks in legend, animation (reduced-motion
  respected), region zoom, SVG download, full screen, shareable URL,
  missing ≠ zero styling, table twin retained. Side-by-side period
  comparison and PNG export deferred (change-map code path exists in
  drawChoropleth; not exposed in UI yet).
- Phase 7: homepage search → national headlines (population-weighted
  PM2.5 29.0 µg/m³ 2024, area-weighted permanent water 1.73%,
  median July normal 28.6 °C, population) → map → tasks; profile
  hierarchy retained with compact source/method link per indicator.
- Phase 8: Analysis page inequality (weighted means, P10–P90,
  P90/P10, CV, Gini/Theil non-negative only) + population-above-
  threshold exposure, labelled district-level not individual.
- Phase 9: hotspots count-of-conditions (PM2.5, salinity,
  degradation, water stress, biodiversity), relative/documented
  absolute (PM2.5 WHO 5 µg/m³) thresholds, missing shown, periods
  listed, CSV + map, no composite index/probability.
- Phase 10: 72 new keys × 5 languages, terminology glossary, fixes
  (75 ta körsatkiç, Tuman profili, Yangiyöl şahri), focus-visible,
  reduced motion, 390px/desktop render checks, no overflow/errors.
  Karakalpak native review still pending (labelled).
- Phase 11: source manifest (75) + check_sources.py (offline schema/
  checksum validation; availability check read-only, last-known-good
  retained, quarantine documented in docs/DATA_MAINTENANCE.md).
  No workflow file changed (owner-applied if scheduling is wanted).
- Phase 12: data dictionary, geography crosswalk (206→205),
  source manifest, spatial adjacency downloads; manifest 110 files
  sha256; centralised citations + compact per-indicator link.
- Phase 13: queen adjacency (205 groups, 1 isolated: 1730226),
  Global Moran's I on Analysis page, descriptive only — permutation
  significance / LISA / Gi* deferred, not claimed.
- Phase 14: docs/CLIMATE_SCENARIOS.md audit; normals/reanalysis/
  projections/live separated; SSP1-2.6 gap retained; air vs
  land-surface temperature never combined.
- Phase 15: checker 1,653 ok ALL OK; staging succeeds (72 MB,
  1,030 static pages, sitemap incl. analysis.html); Playwright
  desktop+390px, five languages spot-checked, zero page errors,
  zero horizontal overflow. Initial transfer (gzip): index 0.9 KB,
  app.js 43.1 KB, language.js 36.8 KB, style 6.2 KB, registry
  21.7 KB, boundaries 43.4 KB. Baseline app.js 112,652 B raw →
  143,591 B (new analysis/map/ranking code); no performance gain
  claimed.
- Remaining limitations: Karakalpak native review; candidate (not
  official) boundaries; Mann–Kendall serial dependence; Moran
  permutation/LISA deferred; side-by-side map comparison UI and
  PNG export deferred; source-check scheduling needs owner workflow
  edit; upstream re-verification sample not re-run in this pass
  (registry values unchanged except metadata + Yangiyöl name fix).

## v1.1.0 scientific validation (2026-12-26)
- P0-1 hotspots: exceeded/assessed/unavailable/coverage% per geography;
  all-missing = No Data (never zero risk); none selected disables
  calculation/download; incomplete coverage dashed-outline distinct;
  stale-render token guard. CSV carries assessed/unavailable/coverage.
- P0-2 ranking ties: single tieKey at documented ranking_precision for
  national/regional ranks and top/bottom-ten boundaries; lists never
  overlap after tie extension; rounded positive ("0+") never conflated
  with true zero. Permanent water verified: 205 obs, 20 below 0.005%,
  7 genuine zeros, 2 distinct tie groups below 0.005 (scripts/test_v11.js).
- P0-3 temporal comparability: period modes — contemporary (period end
  >=2023: PM2.5 2024, salinity 2024, degradation 2008–2023) default,
  historical structural vulnerability (biodiversity 2015, water stress
  1979–2019), all-periods mixed explicitly labelled; compatibility
  caption lists each period + class, excluded-by-mode named.
- P0-4 upstream verification: docs/UPSTREAM_VERIFICATION.md — PM2.5,
  permanent water, water stress pass plausibility; salinity/MSA
  plausible not re-verified; land degradation 41.2% vs UNCCD 26% is
  not like-for-like (Band 10 window, variant unrecorded) and must not
  be read as official SDG 15.3.1. No raster re-aggregation this pass.
- P1-5 source monitoring: docs/workflows/source-monitor.yml.proposed +
  docs/SOURCE_MONITOR_WORKFLOW.md prepared for owner paste; workflow
  NOT merged/activated (owner decision). Weekly, read-only data,
  issue on failure, last-known-good preserved.
- P1-6/7 side-by-side year maps (identical fixed classification/scale,
  same zoom, synced hover highlight) + hi-res PNG (2940×1980) and SVG
  export with legend caption, period, unit, source/licence attribution.
- P1-8 spatial inference: seeded permutation Moran (999, seed 20261226;
  PM2.5 I=0.774, p=0.001), Local Moran + Gi* with BH-FDR, isolated
  counted (1). Gi* hot 31 / cold 38 (|z|>1.96 unadjusted).
- P1-9 trend serial dependence: lag-1 residual autocorrelation,
  Mann–Kendall variance inflation (1+r1)/(1-r1) capped ×4, r1 reported.
- P1-10 inequality eligibility by measurement scale (ratio only;
  °C/score/MSA/elevation/categorical excluded even if positive).
- P2: checker ALL OK; formatting + v1.1 tests pass; Playwright analysis
  page five languages × 360/390/412/768/1024/1440/1920, zero overflow/
  page errors. app.js 156,890 B raw / 47.3 KB gzip (v1.0 143,591/43.1).
- Limitations: Karakalpak native review pending; upstream rasters not
  re-aggregated; MSA variant + LPD variant unrecorded in registry;
  source-monitor workflow awaiting owner application.
