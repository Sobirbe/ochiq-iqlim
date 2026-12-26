# Data maintenance — Ochiq EcoAtlas

How the 75 published series are checked and refreshed without ever
silently replacing a published value. Companion files:
`data/source_manifest.json` (per-indicator source manifest, built by
`scripts/build_source_manifest.py`), `scripts/check_sources.py`
(read-only checker), `data/manifest.json` (sha256 of staged files),
`docs/REPRODUCIBILITY.md`, `docs/CLIMATE_SCENARIOS.md`.

**No full automation is claimed.** The checker can prove that the
held copies match their recorded checksums and that source URLs
still answer. It cannot decide that a new source vintage is
methodologically comparable, licence-clear, or worth adopting.
Every data change is reviewed and approved by a person before it
replaces the last known good series (the standing rule in
`docs/METHODS.md`: data changes never merge without approval).

## The source manifest

`python3 scripts/build_source_manifest.py` regenerates
`data/source_manifest.json` from `data/registry.json`. Per indicator
it records: source URL(s), publisher, expected frequency, retrieval
method, reference period, latest observation period, coverage,
licence, series file with byte size and sha256, validation rules,
`last_checked`, and `update_status`.

Honesty conventions, enforced by the builder/checker:

- `last_checked` is **null** for all 75 entries. Building the
  manifest checked no source, so no date is invented. A date may be
  recorded only after a real check (online checker run or manual
  review), as a reviewed edit — the checker itself never writes it.
- `publisher` is derived only from the registry source string,
  licence string, or URL host, with the basis recorded. For 13
  indicators only authors and/or a repository (Zenodo, figshare,
  EnviDat) are named; those are `publisher: "unknown"` — authors are
  not publishers, and the gap is a warning, not filled by guessing.
- 19 of 75 indicators have **no source URL** in the registry
  (56 have URLs; 25 unique URLs in total). Their availability cannot
  be checked automatically; see "Manual and authenticated sources".
- `update_status` is `"last known good retained"` for every entry:
  the published series file is the last known good copy until a
  validated, approved replacement exists.
- Scenario entries have `latest_observation_period: null`: a
  projection horizon (e.g. 2041–2060) is not an observation.

### Expected frequency (inference, not a publisher promise)

Inferred from `period`/`years` with fixed precedence
scenario > historical > static > normal > annual > periodic;
the per-entry `frequency_basis` states the evidence. Current counts:

| Frequency | n | Meaning for maintenance |
|---|---:|---|
| annual | 20 | One new year at a time, subject to source lag (SIAT, ERA5/CAMS point series, PM2.5, population, Esri annual land-cover maps, G3P). An annual source does not oblige publishing every year — Esri maps are published as selected snapshots (2017, 2020, 2025). |
| periodic | 13 | Irregular epochs/windows/assessments (GSW epochs, Sentinel/Landsat summer snapshots, Hansen gross loss, World Bank flood assessment, soil salinity, land degradation). Refresh when the source publishes a new epoch, not on a calendar. |
| static | 13 | Single-version snapshot (Copernicus DEM elevation/slope, HydroLAKES v1.0, RESOLVE ecoregions 2017, SoilGrids SOC, landslide susceptibility, GLOBIO 2015, candidate-geometry area). Refresh only on a new source release or geometry revision. |
| normal | 11 | Climatological baseline (CHELSA 1981–2010, ERA5 1991–2020 normals, TerraClimate deficit baseline, Aqueduct 1979–2019 baselines, Köppen-Geiger 1991–2020). Refresh only when a new baseline/product version is deliberately adopted; never splice baselines. |
| scenario | 11 | Model projection (NEX-GDDP-CMIP6 SSP2-4.5/SSP5-8.5, HighResMIP RCP8.5-like, Köppen-Geiger 2041–2070 SSP2-4.5). Refresh only with a new ensemble/product; see `docs/CLIMATE_SCENARIOS.md`. |
| historical | 7 | Closed period (Aral published series, Hansen 2000 tree cover, CMIP6 historical 1995–2014). No new observations; only corrections/revisions. |
| live | 0 | No registered series is live. The live temperature and air-quality tiles are unregistered runtime fetches in the browser; the checker rejects a `live` claim for a registered series. |

### Retrieval method (evidence-based)

`API` (17: ERA5/CAMS/HighResMIP via Open-Meteo, named as APIs in the
registry source strings), `download` (42: direct file/bucket URL in
the registry, or a build-script download input documented in
`docs/REPRODUCIBILITY.md`), `manual review` (16: everything else —
SIAT portal series, Ochiq Mahalla held copies, transcribed published
values, and series with no URL and no documented download path).
"Manual review" is the default; it is upgraded only on evidence,
never on plausibility.

## Checking: `scripts/check_sources.py`

Read-only in both modes; it writes nothing and downloads no data.

- `--offline`: manifest schema (required fields, frequency/retrieval
  enums, `last_checked` null-or-ISO-date, scenario/live guards),
  manifest↔registry consistency (ids, source, licence, period,
  coverage, URLs), series-file sha256 recomputation against both
  the source manifest and `data/manifest.json`, series JSON parsing
  and id match, and count reconciliation. A checksum mismatch is
  reported as an **anomaly** (unrecorded revision or corruption) —
  the correct response is investigation, not regenerating the
  manifest to make it pass.
- Online (default): offline validation first, then HEAD on each of
  the 25 unique source URLs, falling back to a ranged GET (first
  byte only, body never stored) when HEAD is refused (403/405/501).
  Per-URL timeout (`--timeout`, default 15 s). Redirects, ETag,
  Last-Modified and Content-Length are reported.
- Exit codes: `0` pass (warnings allowed), `1` local validation
  failure, `2` online availability failure (unreachable, 404/410,
  5xx), `64` usage error. `--json` gives a machine-readable report.
- 403/429 is a **warning**, not a failure: it may be bot or rate
  limiting rather than a vanished source. Do not retry in a loop;
  a 429 is a hard stop for that provider in that run (the Open-Meteo
  free-API daily limit was exhausted on 2026-12-25 — see
  `docs/GAPS.md`).
- Revision detection online is limited and stated as such: the
  manifest records no ETag/Last-Modified/Content-Length baseline yet
  (`last_checked` is null; no check has been recorded), so the first
  online run reports current validators as a *proposed* baseline for
  a human to record after review. It cannot prove a source changed.
  Local series checksums are a real baseline and are enforced now.

Suggested cadence: `--offline` on every data change and in CI;
online check before a planned refresh and roughly quarterly for
annual sources, annually for periodic/static/normal/scenario/
historical sources — always as a report to a person, never as an
auto-merge trigger.

## Refresh schedules by dataset type

| Type | Check | Refresh trigger | Notes |
|---|---|---|---|
| Live tiles (unregistered) | Browser fetch at view time | n/a — no stored series | Credited Open-Meteo point values; failure leaves the tile blank/"—", never a stale stored number presented as current. |
| Annual official (SIAT) | After the source's annual release; verify the new year exists before building | New year published | Placeholder all-zero years are dropped and documented, never shown as data. Forest area ends 2023 and is badged stale until SIAT publishes more. |
| Annual modelled point (ERA5/CAMS via Open-Meteo) | Once the just-ended year is complete in the archive | New complete year | Respect API rate limits; a 429 stops the run. Point values stay point values. CAMS dust thresholds are descriptive, not official storm criteria. |
| Annual gridded (Esri land cover, ACAG PM2.5, G3P) | On new product year/version | New map year / product release | Esri: only 6 of 9 classes published, shares need not sum to 100%. PM2.5 annual exposure is never spliced with the current CAMS snapshot. G3P stays national context (no district values). |
| Periodic epochs (GSW, Sentinel/Landsat snapshots, Hansen loss) | On new epoch/release | New epoch window | Ever-water (1984–2024) is never presented as current water; permanent water is its own epoch. Summer snapshots keep their season/year label and coverage gate (LST 177/205 groups; missing stays missing). |
| Assessments (World Bank flood, Aqueduct, soil salinity, land degradation) | On new assessment/version | New assessment | Return-period/baseline labels travel with the values; modelled basin values are not ranked as district measurements. |
| Static (DEM, HydroLAKES, ecoregions, SoilGrids, susceptibility, area) | Annually, or on boundary revision | New source release | District area changes only with a formal boundary revision; Namangan city + district stay one combined group in grid series. |
| Normals (CHELSA, ERA5 normals, Köppen-Geiger baseline) | On new climatology release | Deliberate baseline adoption | Changing a baseline is a methodological decision with relabelling everywhere, not a routine refresh. Different baselines are never differenced. |
| Scenarios (CMIP6 NEX/HighResMIP, Köppen-Geiger projection) | On new ensemble/product | New ensemble adopted | Scenario/ensemble/reference/horizon labels preserved exactly; SSP1-2.6 stays unpublished until an open ensemble is held — never interpolated. |
| Historical (Aral published, Hansen 2000, CMIP6 historical) | On correction notice | Documented correction only | The two Aral series disagree by ~1,000–1,200 km² in overlap years and are never spliced; a correction is recorded as a revision. |

## Conditional download and quarantine

A refresh never overwrites the published series in place:

1. **Check first.** Run the checker (online for availability,
   offline for local integrity). If the source is unchanged or
   unreachable, stop: last known good retained, and the staleness is
   badged by year/period as today.
2. **Download to quarantine.** Candidate inputs go to a quarantine
   directory outside the staged tree (e.g. `work/quarantine/<id>/`,
   gitignored like the rest of `work/`), never into `data/series/`
   and never staged. Record where it came from, when, and the
   licence terms as found that day.
3. **Conditional fetch.** Where the provider supports it, send
   `If-None-Match`/`If-Modified-Since` with the recorded validators
   so an unchanged source costs no download and proves no change.
   Until a validator baseline is recorded (see above), treat every
   download as a candidate, not as evidence of change. Respect rate
   limits and API terms (Open-Meteo free API is non-commercial);
   back off on 429/5xx, do not hammer.
4. **Build the candidate** with the existing build script where one
   exists (`docs/REPRODUCIBILITY.md`); where none exists, the build
   steps are written down before the candidate is trusted.
5. **Validate** (next section) and **diff against last known good**:
   new years, changed historical values (revisions), coverage
   changes, distribution shifts. A candidate that only revises
   history without adding data needs an explicit reason to adopt.
6. **Approve.** A person approves the data change with the diff in
   front of them. Only then does the candidate replace the series
   file, the registry/coverage/period are updated, both manifests
   are regenerated (`build_source_manifest.py`, `build_manifest.py`),
   the checker and site checker pass, and `last_checked` may be set
   to the real check date.
7. **Reject path.** A failed or unapproved candidate stays in
   quarantine or is deleted; the published series is untouched and
   remains last known good. Quarantined material is never staged,
   linked, or cited as published data.

## Validation rules

Per-indicator rules are recorded in the source manifest
(`validation_rules`); the common set:

- **Schema:** candidate parses; indicator id, unit, spatial-support
  class, source and licence match the registry unless the change
  itself is reviewed and recorded; five-language labels updated if
  definitions change.
- **Geography:** spatial support preserved (district-aggregated grid
  205 groups / 206 units, point, modelled basin, regional, national,
  Aral window); point/basin/regional values never relabelled as
  district measurements; candidate OSM/HDX geometry stays labelled
  candidate, not official.
- **Range:** unit-specific bounds (shares 0–100, score 0–5, MSA 0–1,
  day counts 0–366, non-negative mm/km/ha/people, temperature
  flagged outside −40..60 °C, categorical values only from the
  source class set). Out-of-range fails; it is never clipped.
- **Duplicates:** no duplicate (unit, year/period) keys.
- **Coverage:** unit count and observation count reconciled against
  registry coverage; coverage loss is a failure, not a refresh.
  Missing stays missing — never zero-filled, interpolated, or
  replaced by a regional/national value.
- **Revision/anomaly:** any change to an already-published value is
  flagged with old/new values; large distribution shifts vs last
  known good are flagged for review even if in range. Checksum
  changes without a recorded data change are anomalies.
- **Licence:** terms re-verified at refresh time; attribution travels
  with the data; held/unpublished material (CC BY-NC, no-licence,
  login-walled — see `docs/REPRODUCIBILITY.md`) stays unpublished
  unless terms change and are recorded.
- **Labels:** baseline/scenario/epoch/season labels preserved
  exactly; air vs land-surface temperature never combined; modelled
  stays labelled modelled.

## Failure recovery

- **Source unreachable / 5xx / timeout:** retain last known good,
  badge staleness by period, retry on the next scheduled check.
  Never substitute a different source silently.
- **404/410 (source moved or gone):** retain last known good; find
  the successor location manually, verify it is the same dataset and
  licence, then update `source_urls` as a reviewed registry change.
- **403/429:** treat as access/rate limiting until proven otherwise;
  stop, do not loop-retry, review manually (API key, terms, or
  waiting period may apply).
- **Candidate fails validation:** quarantine stays quarantined;
  published data untouched. Fix the build or wait for a corrected
  source vintage; do not relax rules to pass a candidate.
- **Checksum anomaly in held copy:** stop; compare against
  `data/manifest.json` and version history to find whether it was an
  unrecorded revision or corruption. Restore the last known good
  bytes or record the revision properly — never just regenerate
  manifests over an unexplained change.
- **Licence change at source:** freeze refreshes for that indicator,
  keep the last licence-clear vintage published with its attribution,
  and record the change; republication under new terms is a decision,
  not a default.
- **Boundary revision:** area and every district-aggregated series
  are affected together; treat as a programme of rebuilds with
  coverage reconciliation, not a per-series refresh.

## Manual and authenticated sources

- **No-URL series (19)** cannot be availability-checked: Aqueduct
  flood risk, Hansen tree cover (2), land degradation, soil salinity,
  SoilGrids SOC, GLOBIO MSA, landslide susceptibility, ACAG PM2.5,
  population context, district area, CHELSA (4), G3P, Köppen-Geiger
  class (2), ecoregion name. Several have DOIs or dataset names in
  the source/licence strings (CHELSA EnviDat DOI, G3P DOI, Zenodo
  deposits) — recording canonical URLs for them in the registry is
  the single highest-value maintenance fix, but it is a registry
  edit for the owner/parent to make, not something this manifest
  invents.
- **Manual-review series (16)** — SIAT portal, Ochiq Mahalla held
  copies, transcribed Aral values, and no-URL modelled cross-sections
  — are checked by a person opening the source, confirming the
  vintage and terms, and recording the date. Transcribed published
  values are re-checked against the paper, not scraped.
- **Authenticated / login-walled sources stay gaps** until terms
  allow use: glacier runoff (NSIDC login), MODIS dust-storm frequency
  (Earthdata login), Uzhydromet station data (no reuse terms),
  WDPA polygons (redistribution unverified) — see `docs/GAPS.md`.
  Credentials are never embedded in scripts or the manifest; an
  authenticated download is a manual, recorded step.
- **API terms:** Open-Meteo free API use is non-commercial with
  Copernicus/ECMWF attribution; if the site's status changes, the
  API-sourced series (17) need a terms review before further refresh.
