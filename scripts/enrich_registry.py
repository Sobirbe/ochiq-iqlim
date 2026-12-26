#!/usr/bin/env python3
"""Enrich data/registry.json with v1.0 analytical/display metadata.

Idempotent. Derives only from existing registry fields; unknown
publication/retrieval/version stay null, never invented. The registry
becomes authoritative for direction, precision, trend eligibility,
dataset type/freshness logic and multidimensional evidence quality
(separate from ranking eligibility).
"""
import json, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH = os.path.join(ROOT, "data/registry.json")

DIRECTION_OVERRIDES = {
    "tree_cover_loss_share_2001_2025": "higher_worse",
    "land_degradation_share_sdg1531": "higher_worse",
    "soil_salinity_share_ece_gt4": "higher_worse",
    "soc_stock_0_30cm": "higher_better",
    "biodiversity_intactness_msa": "higher_better",
    "landslide_susceptibility_high_share": "higher_worse",
    "pm25_exposure_population_weighted": "higher_worse",
}
# Natural geography/climate is descriptive, never performance.
DESCRIPTIVE = ("temperature", "precipitation", "elevation", "slope",
               "koppen", "ecoregion", "soil_moisture", "evapotranspiration",
               "aridity", "population_context", "district_area")

def precision(unit):
    if unit in ("°C", "µg/m³", "mm", "mm/year", "mm/month", "mm/day"):
        return 1
    if "%" in unit or unit in ("score 0-5", "MSA 0-1", "m³/m³",
                               "percentage points"):
        return 2
    if unit in ("people", "km2", "km²", "days", "days/year",
                "thousand hectares"):
        return 0
    return 2

def dataset_type(m):
    p = (m.get("period") or "").lower(); i = m["id"].lower()
    if "ssp" in i or "2041" in p or "2050" in p or "projection" in p:
        return "future_scenario"
    if "normal" in p or "climatology" in p or "1981" in p or "1991–2020" in p:
        return "climate_normal"
    if "live" in p or "current" in i:
        return "live_observation"
    if m["spatial_support"] == "feature_polygon" or "geometry" in p:
        return "static_geography"
    yrs = m.get("years") or []
    if len(yrs) >= 3:
        return "annual_series"
    if len(yrs) == 2:
        return "periodic_product"
    return "historical_snapshot"

def quality(m):
    sup, qf = m["spatial_support"], m.get("quality_flag") or ""
    cov = m.get("coverage") or {}
    n = cov.get("districts_with_data") or cov.get("n") or cov.get("districts")
    spatial = {"district_measured": "high", "district_aggregated_grid": "medium",
               "feature_polygon": "medium", "point_station": "low",
               "district_aggregated_modelled_basin": "low",
               "regional_context": "low", "national_context": "low",
               "aral_window_context": "low"}.get(sup, "medium")
    # Official provenance alone never makes evidence "high".
    provenance = "high" if (m.get("source") and m.get("source_urls")) else "medium"
    method = "high" if sup == "district_measured" else \
        "low" if "modelled" in sup or qf == "modelled" else "medium"
    yrs = m.get("years") or (list(range(cov["years"][0], cov["years"][1]+1)) if cov.get("years") else [])
    temporal = "high" if len(yrs) >= 10 else "medium" if len(yrs) >= 3 else "low"
    coverage = "high" if n and n >= 200 else "medium" if n and n >= 100 else \
        "low" if n else "medium"
    validation = "medium" if (m.get("source_urls") and m.get("licence")) else "low"
    comparability = "medium" if len(yrs) >= 2 else "low"
    end = max(yrs) if yrs else None
    recency = "high" if end and end >= 2024 else "medium" if end and end >= 2020 \
        else "low"
    dims = {"provenance": provenance, "measurement_method": method,
            "spatial_representativeness": spatial,
            "temporal_completeness": temporal, "spatial_coverage": coverage,
            "validation_evidence": validation, "comparability": comparability,
            "observation_recency": recency}
    score = sum({"high": 2, "medium": 1, "low": 0}[v] for v in dims.values())
    summary = "high" if score >= 12 else "medium" if score >= 6 else "low"
    return dims, summary

def main():
    reg = json.load(open(PATH, encoding="utf-8"))
    for m in reg["indicators"]:
        unit = m.get("unit") or ""
        direction = DIRECTION_OVERRIDES.get(m["id"])
        if not direction:
            if m.get("rankable") is False:
                direction = "not_rankable"
            elif m.get("polarity") in ("higher_better", "higher_worse"):
                direction = m["polarity"]
            elif any(k in m["id"] for k in DESCRIPTIVE):
                direction = "descriptive"
            else:
                direction = "context_dependent"
        yrs = m.get("years") or []
        dims, summary = quality(m)
        m.update({
            "indicator_id": m["id"],
            "measurement_type": ("categorical" if "categorical" in unit else
                "modelled_estimate" if "modelled" in m["spatial_support"]
                or m.get("quality_flag") == "modelled" else
                "satellite_derived" if m["spatial_support"] ==
                "district_aggregated_grid" else
                "measured" if m["spatial_support"] == "district_measured"
                else "derived_aggregate"),
            "temporal_support": m.get("period") or
                (f"{yrs[0]}–{yrs[-1]}" if yrs else None),
            "source_version": m.get("source_version"),
            "observation_period": m.get("period"),
            "publication_date": m.get("publication_date"),
            "retrieval_date": m.get("retrieval_date"),
            "expected_update_frequency": {
                "live_observation": "daily", "annual_series": "annual",
                "periodic_product": "periodic",
                "historical_snapshot": "none_expected",
                "climate_normal": "decadal", "future_scenario": "per_release",
                "static_geography": "per_release"}[dataset_type(m)],
            "dataset_type": dataset_type(m),
            "geography_version": "candidate OSM/HDX boundaries, 205 groups / "
                "206 units, Namangan combined (not official)",
            "aggregation_method": m.get("aggregation_method") or
                ("area-weighted district aggregation" if
                 m["spatial_support"] == "district_aggregated_grid" else
                 "as published at stated spatial support"),
            "weighting_method": ("population-weighted" if
                "population_weighted" in m["id"] else
                "area-weighted" if m["spatial_support"] ==
                "district_aggregated_grid" else "none"),
            "denominator": m.get("denominator") or
                ("district area" if "%" in unit and "district" in unit else
                 "stated unit; see source record"),
            "reporting_precision": precision(unit),
            "ranking_precision": precision(unit),
            "direction": direction,
            "trend_eligible": len(yrs) >= 2 and "categorical" not in unit
                and dataset_type(m) not in ("future_scenario", "climate_normal"),
            "comparability_group": f"{m['theme']}:{m['spatial_support']}:{unit}",
            "quality_dimensions": dims,
            "evidence_quality": summary,
            "known_limitations": m.get("known_limitations") or
                "See source/methodology record; spatial support and period "
                "qualify every value. Missing is never zero.",
            "scenario": ("SSP scenario — see period/source" if
                         dataset_type(m) == "future_scenario" else None),
            "reference_period": m.get("period"),
        })
    reg["v1_metadata"] = {
        "enriched_by": "scripts/enrich_registry.py",
        "note": "Direction/precision/trend/quality/freshness rules live in "
                "the registry; evidence quality is separate from ranking "
                "eligibility; unknown dates/versions are null."}
    with open(PATH, "w", encoding="utf-8") as fh:
        json.dump(reg, fh, ensure_ascii=False, indent=1)
        fh.write("\n")
    print(f"enriched {len(reg['indicators'])} indicators")

if __name__ == "__main__":
    main()
