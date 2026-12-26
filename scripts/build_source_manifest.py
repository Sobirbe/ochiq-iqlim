#!/usr/bin/env python3
"""Build data/source_manifest.json from data/registry.json.

One entry per published indicator (75 at v0.9.4): source URL(s),
publisher, expected update frequency, retrieval method, latest
observation/reference period, licence, coverage, series-file sha256,
validation rules and update status.

Honesty rules (see docs/DATA_MAINTENANCE.md):
- ``last_checked`` is always null here. Building this manifest is not
  a source check; only a real run of scripts/check_sources.py (or a
  manual review) may set a date, and that edit is a human decision.
- ``publisher`` is derived only from the registry source string,
  licence string or URL host. Where only authors/a repository are
  named, it is "unknown" -- authors are not publishers.
- ``expected_frequency`` is an inference from period/years (rules in
  ``infer_frequency``), not a publisher promise.
- ``retrieval_method`` is "manual review" unless the registry or
  docs/REPRODUCIBILITY.md gives evidence of an API or a download.
- ``update_status`` is "last known good retained" for every entry:
  the published series file is the last known good copy until a
  validated replacement is approved (quarantine rule).

Standard library only. Usage:
    python3 scripts/build_source_manifest.py [--generated-on YYYY-MM-DD]
"""
import argparse
import collections
import datetime
import hashlib
import json
import os
import re
import sys
import urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REGISTRY = os.path.join(ROOT, "data/registry.json")
DATA_MANIFEST = os.path.join(ROOT, "data/manifest.json")
OUT = os.path.join(ROOT, "data/source_manifest.json")

FREQUENCIES = ("live", "annual", "periodic", "historical", "normal",
               "scenario", "static")
RETRIEVAL_METHODS = ("manual review", "API", "download")
UPDATE_STATUS = "last known good retained"

# Publisher derivation, keyed by registry source_short. The basis is
# recorded per entry; anything not listed falls back to "unknown".
PUBLISHERS = {
    "SIAT": ("National Statistics Agency of Uzbekistan (SIAT)",
             "registry source string"),
    "Sentinel-2 via Ochiq Mahalla": (
        "Ochiq Mahalla (held copy); Copernicus Sentinel-2 (origin)",
        "registry source string"),
    "Landsat via Ochiq Mahalla": (
        "Ochiq Mahalla (held copy); Landsat (origin)",
        "registry source string"),
    "TerraClimate via Ochiq Mahalla": (
        "Ochiq Mahalla (held copy); TerraClimate (origin)",
        "registry source string"),
    "EC JRC/Google GSW v1.5": (
        "European Commission Joint Research Centre / Google",
        "registry source string"),
    "WRI Aqueduct 4.0": ("World Resources Institute (WRI)",
                         "registry source string"),
    "Hansen GFC 2025 v1.13": (
        "Hansen / University of Maryland / Google / USGS / NASA",
        "registry licence string"),
    "ISRIC SoilGrids 2.0": ("ISRIC", "registry source string"),
    "NASA LHASA": ("NASA", "registry source string"),
    "ACAG PM2.5": (
        "Atmospheric Composition Analysis Group, Washington "
        "University in St. Louis", "registry licence string"),
    "OpenStreetMap + HDX (ODbL)": (
        "OpenStreetMap contributors / HDX COD-AB",
        "registry source string"),
    "Esri/Impact Observatory/Microsoft": (
        "Esri / Impact Observatory / Microsoft",
        "registry source string"),
    "World Bank flood hazard (2022)": (
        "World Bank (GFDRR/SFRARR programme; RED)",
        "registry source string"),
    "HydroLAKES v1.0": ("HydroSHEDS (HydroLAKES)",
                        "URL host data.hydrosheds.org"),
    "Copernicus CAMS via Open-Meteo": (
        "Copernicus Atmosphere Monitoring Service (ECMWF), "
        "distributed via Open-Meteo", "registry source string"),
    "CMIP6 HighResMIP via Open-Meteo": (
        "Open-Meteo (distributor); CMIP6 HighResMIP modelling "
        "groups (originators, not named in registry)",
        "registry source string"),
    "NASA NEX-GDDP-CMIP6": ("NASA (NCCS); AWS Open Data registry",
                            "registry source string and URL hosts"),
    "Copernicus DEM GLO-90": (
        "Copernicus programme (ESA/European Union; DLR and Airbus "
        "Defence and Space)", "registry licence string"),
    "ERA5 (Copernicus/ECMWF) via Open-Meteo": (
        "Copernicus Climate Change Service / ECMWF, distributed "
        "via Open-Meteo", "registry source string"),
    "RESOLVE Ecoregions 2017": ("RESOLVE", "registry source string"),
    "G3P (Güntner et al. 2024)": ("GFZ Data Services",
                                  "registry licence string"),
}
# Named authors / repositories only: publisher honestly unknown.
PUBLISHER_UNKNOWN = {
    "Kravtsova (2005)": "author named; journal/publisher not in registry",
    "Chang et al. (2025)": "authors named; journal/publisher not in registry",
    "Trends.Earth SDG 15.3.1": "Zenodo deposit named in licence; "
                               "publisher not in registry",
    "Wang et al. soil salinity maps": "authors and Zenodo deposit named; "
                                      "publisher not in registry",
    "GLOBIO4 (Schipper et al. 2020)": "authors named; publisher not "
                                      "in registry",
    "CHELSA V2.1": "authors and EnviDat repository (DOI in source "
                   "string); publisher not in registry",
    "Beck et al. (2023) Köppen-Geiger": "authors and figshare "
                                        "repository named; publisher "
                                        "not in registry",
}

# Download evidence from docs/REPRODUCIBILITY.md build-script inputs,
# for series whose registry entry has no direct file URL.
SCRIPT_DOWNLOAD_IDS = {
    # build_aqueduct_water_stress.py / build_aqueduct_flood_risk.py:
    # Aqueduct zip in work/aqueduct/
    "baseline_water_stress", "flood_risk_score",
    # build_hansen_tree_cover_change.py: Hansen tiles in work/
    "tree_cover_ge30_share_2000", "tree_cover_loss_share_2001_2025",
    # build_imrs_plates_v07.py: downloads in work/imrs/, work/v07/
    "chelsa_temperature_january_1981_2010",
    "chelsa_temperature_july_1981_2010",
    "chelsa_precipitation_january_1981_2010",
    "chelsa_precipitation_july_1981_2010",
    "koppen_geiger_dominant_class_share_1991_2020",
    "koppen_geiger_dominant_class_share_2041_2070_ssp245",
    "koppen_geiger_dominant_class_1991_2020",
    "koppen_geiger_dominant_class_2041_2070_ssp245",
    "ecoregion_dominant_name", "groundwater_storage_anomaly_g3p",
}

STATIC_IDS = {
    "soc_stock_0_30cm", "landslide_susceptibility_high_share",
    "district_area_context", "biodiversity_intactness_msa",
    "lake_reservoir_area_share_hydrolakes",
    "lake_reservoir_count_hydrolakes",
    "ecoregion_dominant_share", "ecoregion_dominant_name",
}
ANNUAL_IDS = {
    # Annual product/series even where the period string is terse.
    "pm25_exposure_population_weighted",  # 2015-2024, 2050 obs = 205x10
    "population_context",                 # 2010-2026 annual context
    "groundwater_storage_anomaly_g3p",    # annual mean anomaly series
}


def infer_frequency(ind):
    """Return (frequency, basis). Precedence is deliberate and
    documented in docs/DATA_MAINTENANCE.md:

    scenario > historical > static > normal > annual > periodic
    (static before normal so a modelled baseline cross-section such
    as SoilGrids SOC is a snapshot, not a climatological normal).
    "live" never matches a registered series: the live temperature /
    air-quality tiles are unregistered runtime fetches (see
    docs/CLIMATE_SCENARIOS.md), so no entry may claim it.
    """
    iid, period = ind["id"], (ind.get("period") or "")
    text = f"{iid} {period}".lower()
    years = ind.get("years") or []
    if re.search(r"ssp245|ssp585|ssp2-4\.5|ssp5-8\.5|rcp85|"
                 r"2031_2050|2041_2060|2041–2070|2041-2070", text) \
            and "historical" not in text:
        return "scenario", ("future projection horizon/scenario marker "
                            f"in id/period ({period!r}); updates only "
                            "with a new model ensemble/product version")
    if "historical_1995_2014" in text or iid in (
            "aral_sea_remaining_water_area_kravtsova_2005",
            "aral_sea_remaining_water_area_chang_2025",
            "tree_cover_ge30_share_2000"):
        return "historical", ("closed historical period "
                              f"({period!r}); no new observations "
                              "expected, only corrections/revisions")
    if iid in STATIC_IDS or "copernicus_dem" in iid \
            or "static" in text or "candidate geometry" in text:
        return "static", ("single-version snapshot/map "
                          f"({period!r}); updates only on a new "
                          "source release or geometry revision")
    if re.search(r"climatology|normal|baseline|1991–2020|1981–2010|"
                 r"1979-2019|1979–2019", text):
        return "normal", ("climatological baseline/normal period "
                          f"({period!r}); updates only when a new "
                          "baseline or product version is adopted")
    consecutive = len(years) >= 3 and years == list(
        range(years[0], years[-1] + 1))
    if consecutive or "annual" in text or iid in ANNUAL_IDS:
        return "annual", ("annual series/maps in years/period "
                          f"({period!r}); expect one new year at a "
                          "time, subject to source lag")
    return "periodic", ("irregular epochs, windows or snapshots "
                        f"({period!r}); refresh when the source "
                        "publishes a new epoch/assessment, not on "
                        "a fixed annual cadence")


def retrieval(ind):
    """Return (method, basis); manual review unless evidence exists."""
    urls = ind.get("source_urls") or []
    source = ind.get("source") or ""
    if "open-meteo" in source.lower() and "api" in source.lower():
        return "API", "registry source string names an Open-Meteo API"
    if ind["id"] in SCRIPT_DOWNLOAD_IDS:
        return "download", ("build-script download input documented "
                            "in docs/REPRODUCIBILITY.md")
    for url in urls:
        host = urllib.parse.urlparse(url).netloc
        if url.endswith(".zip") or host in (
                "registry.opendata.aws",
                "io-10m-annual-lulc.s3.us-west-2.amazonaws.com",
                "global-surface-water.appspot.com"):
            return "download", f"direct file/bucket/download URL: {url}"
    return "manual review", ("no API or direct-download evidence in "
                             "registry/docs; a person checks the "
                             "source page and licence before any "
                             "refresh")


def publisher(ind):
    short = ind.get("source_short") or ""
    if short in PUBLISHERS:
        name, basis = PUBLISHERS[short]
        return name, f"derived from {basis}: {short!r}"
    if short in PUBLISHER_UNKNOWN:
        return "unknown", PUBLISHER_UNKNOWN[short]
    hosts = sorted({urllib.parse.urlparse(u).netloc
                    for u in ind.get("source_urls") or []})
    return "unknown", ("source_short not in publisher table; URL "
                       f"hosts {hosts or 'none'} do not identify a "
                       "publisher on their own")


def validation_rules(ind, frequency):
    unit = ind.get("unit") or ""
    rules = [
        "schema: candidate parses, indicator id matches registry id, "
        "unit/spatial_support/source/licence unchanged unless the "
        "change is itself reviewed and recorded",
        "coverage: unit count and observations reconciled against "
        "registry coverage; coverage loss is a failure, not a refresh",
        "duplicates: no duplicate (unit, year/period) keys",
        "missing stays missing: nulls are never zero-filled, "
        "interpolated or replaced by a regional/national value",
        "geography: spatial_support class preserved; district groups "
        "stay 205 (206 units, Namangan combined) unless boundaries "
        "are formally revised; point/basin/regional values are never "
        "relabelled as district measurements",
        "revision: any change to an already-published value is "
        "flagged as a revision with old/new values, never silently "
        "overwritten",
        "licence: source terms re-verified before republication; "
        "attribution text travels with the data",
    ]
    if unit.startswith("%") or "share" in unit or unit == "% land degraded":
        if "change" in ind["id"]:
            rules.append("range: percentage change may be negative; "
                         "flag |value| > 100 for review")
        else:
            rules.append("range: shares within 0-100 (values outside "
                         "fail; Esri class shares need not sum to 100 "
                         "because only 6 of 9 classes are published)")
    elif unit == "score 0-5":
        rules.append("range: score within 0-5")
    elif unit == "MSA 0-1":
        rules.append("range: MSA within 0-1")
    elif unit in ("days/year", "days"):
        rules.append("range: day counts >= 0 and <= 366 per year "
                     "(dry-spell length may approach the window "
                     "length; flag, do not clip)")
    elif unit.startswith(("mm", "km", "thousand hectares", "people",
                          "t/ha", "µg/m³", "m³/m³")) \
            and "change" not in ind["id"]:
        rules.append(f"range: {unit} values >= 0; large jumps vs the "
                     "last known good series are flagged as anomalies")
    elif unit == "°C":
        rules.append("range: temperature plausible for Uzbekistan "
                     "(flag outside -40..60 °C; land-surface and air "
                     "temperature are never combined or spliced)")
    elif "categorical" in unit or "class" in unit:
        rules.append("range: categorical values from the source class "
                     "set only; new/renamed classes fail until the "
                     "five-language labels are reviewed")
    if frequency == "scenario":
        rules.append("scenario: scenario, ensemble, reference period "
                     "and horizon labels preserved exactly; never "
                     "presented as a forecast or observation, never "
                     "interpolated to an unpublished scenario")
    if frequency == "normal":
        rules.append("baseline: reference period label preserved; "
                     "values from different baselines are never "
                     "differenced or spliced")
    return rules


def sha256_of(rel):
    with open(os.path.join(ROOT, rel), "rb") as fh:
        data = fh.read()
    return hashlib.sha256(data).hexdigest(), len(data)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--generated-on", default=datetime.date.today()
                    .isoformat(),
                    help="manifest generation date (default today); "
                         "this is NOT a source-check date")
    ap.add_argument("--out", default=OUT, help="output path")
    args = ap.parse_args(argv)

    with open(REGISTRY, encoding="utf-8") as fh:
        registry = json.load(fh)
    indicators = registry["indicators"]
    staged = {}
    if os.path.isfile(DATA_MANIFEST):
        with open(DATA_MANIFEST, encoding="utf-8") as fh:
            staged = {f["path"]: f for f in json.load(fh)["files"]}

    entries, problems = [], []
    for ind in indicators:
        rel = ind.get("series_file")
        if not rel or not os.path.isfile(os.path.join(ROOT, rel)):
            problems.append(f"{ind['id']}: series file missing {rel!r}")
            continue
        digest, size = sha256_of(rel)
        in_staged = rel in staged
        if in_staged and staged[rel]["sha256"] != digest:
            problems.append(f"{ind['id']}: sha256 differs from "
                            "data/manifest.json (regenerate it or "
                            "investigate before trusting either)")
        frequency, freq_basis = infer_frequency(ind)
        method, method_basis = retrieval(ind)
        pub, pub_basis = publisher(ind)
        period = ind.get("period")
        entries.append({
            "id": ind["id"],
            "theme": ind.get("theme"),
            "unit": ind.get("unit"),
            "spatial_support": ind.get("spatial_support"),
            "polarity": ind.get("polarity"),
            "rankable": ind.get("rankable"),
            "quality_flag": ind.get("quality_flag"),
            "source": ind.get("source"),
            "source_short": ind.get("source_short"),
            "source_urls": ind.get("source_urls") or [],
            "publisher": pub,
            "publisher_basis": pub_basis,
            "expected_frequency": frequency,
            "frequency_basis": freq_basis,
            "retrieval_method": method,
            "retrieval_basis": method_basis,
            "reference_period": period,
            "years": ind.get("years"),
            # A projection horizon is not an observation.
            "latest_observation_period": (
                None if frequency == "scenario" else period),
            "coverage": ind.get("coverage"),
            "licence": ind.get("licence"),
            "series_file": rel,
            "series_bytes": size,
            "series_sha256": digest,
            "in_data_manifest": in_staged,
            "validation_rules": validation_rules(ind, frequency),
            "last_checked": None,
            "update_status": UPDATE_STATUS,
        })

    if problems:
        for p in problems:
            print(f"::error::{p}", file=sys.stderr)
        return 1

    manifest = {
        "schema_version": 1,
        "generated_on": args.generated_on,
        "generated_by": "scripts/build_source_manifest.py",
        "generated_from": "data/registry.json",
        "registry_sha256": sha256_of("data/registry.json")[0],
        "note": ("Per-indicator source/maintenance manifest. "
                 "last_checked is null for every entry: building "
                 "this file checked no source. Frequencies are "
                 "inferences, publishers are derivations (unknown "
                 "where only authors/a repository are named), and "
                 "every published series is 'last known good "
                 "retained' until a validated replacement is "
                 "approved. See docs/DATA_MAINTENANCE.md."),
        "counts": {
            "indicators": len(entries),
            "with_source_urls": sum(bool(e["source_urls"])
                                    for e in entries),
            "without_source_urls": sum(not e["source_urls"]
                                       for e in entries),
            "unique_source_urls": len({u for e in entries
                                       for u in e["source_urls"]}),
            "publisher_unknown": sum(e["publisher"] == "unknown"
                                     for e in entries),
            "by_expected_frequency": dict(sorted(collections.Counter(
                e["expected_frequency"] for e in entries).items())),
            "by_retrieval_method": dict(sorted(collections.Counter(
                e["retrieval_method"] for e in entries).items())),
        },
        "indicators": entries,
    }
    with open(args.out, "w", encoding="utf-8") as fh:
        fh.write(json.dumps(manifest, ensure_ascii=False, indent=1)
                 + "\n")
    print(f"source manifest: {len(entries)} indicators, "
          f"{manifest['counts']['without_source_urls']} without "
          f"source URLs, frequencies "
          f"{manifest['counts']['by_expected_frequency']}, "
          f"retrieval {manifest['counts']['by_retrieval_method']} "
          f"-> {os.path.relpath(args.out, ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
