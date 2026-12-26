#!/usr/bin/env python3
"""Stage ONLY the public allowlist into _site (deploy leakage fix,
2026-12-25). The old workflow copied all of data/ and docs/, which
published removed-scope series and internal IMRS transcription notes
by URL. This script is the single allowlist: the GitHub Pages
workflow runs it instead of cp -r (see docs/DEPLOY_ALLOWLIST.md for
the exact workflow lines; the Muse GitHub App cannot edit workflow
files, so the owner applies that change).

Usage: python3 scripts/stage_site.py [outdir]   (default _site)
Exit 1 if a required file is missing or an excluded file would stage.
"""
import json
import os
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "_site")
if not os.path.isabs(OUT):
    OUT = os.path.join(ROOT, OUT)

# Root files that are public.
ROOT_FILES = ["index.html", "aral.html", "data.html", "plates.html",
              "rankings.html", "analysis.html",
              "profile.html", "robots.txt", "sitemap.xml", "og.png",
              "version.json", "LICENSE", "LICENSE-DATA.md", "CHANGELOG.md",
              "CITATION.cff", "README.md", "PROJECT_PROGRESS.md"]
# Public docs only. Internal notes stay in the repo, never deployed:
# IMRS_ATLAS_PAGES.md, IMRS_DOWNLOAD_2026-12-24.md,
# IMRS_HSE_ATLAS_SOURCES.md, ECOATLAS_SOURCE.md, OVERNIGHT_2026-12-24.md,
# REPO_SETUP.md, SITE_SKELETON.md, DEPLOY_ALLOWLIST.md.
DOC_FILES = ["docs/METHODS.md", "docs/GAPS.md", "docs/ROADMAP.md",
             "docs/WATER.md", "docs/CLIMATE_HAZARDS.md",
             "docs/IMRS_PLATES_V07.md", "docs/REPRODUCIBILITY.md",
             "docs/ORTHOGRAPHY.md", "docs/REPORT.md",
             "docs/DATA_MAINTENANCE.md", "docs/CLIMATE_SCENARIOS.md",
             "docs/UPSTREAM_VERIFICATION.md",
             "docs/SOURCE_MONITOR_WORKFLOW.md"]
# Data downloads / core files (series files come from the registry).
# v0.9.0 optimisation: slim runtime JSON staged for the front end
# (full climate_hazards/aqueduct files stay as downloads); unused
# duplicates no longer staged (repo-only, checker-guarded):
# data/gsw_district_surface_water.json (CSV is the download),
# data/water_phase1_hooks.json (integration record),
# data/unep_atlas2025_built_up_area_region.csv (built-up table,
# removed from the site 2026-12-26 with atlas Table 5),
# data/aral_area_published.json (CSV is the download).
DATA_FILES = ["data/registry.json", "data/indicator_registry.json",
              "data/district_names.json", "data/boundaries.geojson",
              "data/aral_rivers.json", "data/climate_hazards.json",
              "data/climate_hazards_runtime.json",
              "data/aqueduct_runtime.json",
              "data/groundwater_g3p.json", "data/environment.csv",
              "data/manifest.json", "data/spatial_adjacency.json",
              "data/source_manifest.json",
              "data/data_dictionary.json",
              "data/geography_crosswalk.json",
              "data/gsw_district_surface_water.csv",
              "data/aqueduct_district_water_stress.csv",
              "data/aqueduct_district_water_stress.json",
              "data/aral_area_published.csv",
              "data/aral_gsw_window.csv", "data/aral_gsw_window.json"]
# UNEP digitised tables: kept public ONLY under the non-commercial
# educational carve-out in LICENSE-DATA.md (not CC BY).
ATLAS_DIR = "data/atlas"
ASSET_DIR = "assets"

# Never staged, even if an allowlist entry is edited carelessly.
EXCLUDED_SUBSTRINGS = ["sewage_share", "gas_share", "hot_water_share",
                       "heating_share", "drinking_water",
                       "siat_drinking", "IMRS_ATLAS_PAGES",
                       # v0.9.0 removed_optimisation series: files
                       # retained in repo for provenance, never staged
                       "crop_alfalfa_harvested_area_share_cropgrids",
                       "crop_barley_harvested_area_share_cropgrids",
                       "crop_grape_harvested_area_share_cropgrids",
                       "crop_maize_harvested_area_share_cropgrids",
                       "crop_potato_harvested_area_share_cropgrids",
                       "crop_rice_harvested_area_share_cropgrids",
                       "crop_sunflower_harvested_area_share_cropgrids",
                       "crop_tomato_harvested_area_share_cropgrids",
                       "crop_all173_physical_area_share_cropgrids",
                       "crop_major10_harvested_area_share_cropgrids",
                       "built_volume_total_ghsl",
                       "hydropower_operating_plant_count",
                       "solid_waste_removed", "waste_to_recycling",
                       "waste_collection_points",
                       # v0.9.0 unstaged unused duplicates
                       "gsw_district_surface_water.json",
                       "water_phase1_hooks",
                       "unep_atlas2025_built_up_area_region",
                       "aral_area_published.json",
                       # 2026-12-26 pressure-scope removal: all
                       # pressure/resource series, withdrawal and
                       # Plate XII solar/wind (removed_scope in the
                       # canonical registry; files retained in repo)
                       "built_up_share_ghsl", "air_pollutant_emissions",
                       "built_volume_density_ghsl",
                       "crop_all173_harvested_area_share_cropgrids",
                       "crop_cotton_harvested_area_share_cropgrids",
                       "crop_wheat_harvested_area_share_cropgrids",
                       "landcover_built_share_esri",
                       "landcover_crops_share_esri",
                       "hydropower_operating_capacity_mw",
                       "hydropower_planned_capacity_mw",
                       "wind_speed_100m_mean", "solar_pv_potential",
                       "solar_ghi_point",
                       "wind_capacity_factor_iec3_100m",
                       "wind_power_density_100m",
                       "wind_yield_3mw_theoretical",
                       "water_withdrawal_total",
                       "water_withdrawal_by_sector",
                       "siat_water_withdrawal_national",
                       "cmip6_summer_wind_speed_historical_1995_2014_nex",
                       "cmip6_summer_wind_speed_change_2041_2060_ssp245_nex",
                       "cmip6_summer_wind_speed_change_2041_2060_ssp585_nex",
                       # pressure atlas tables (repo-only now)
                       "table05_built_up_area_region",
                       "table07_aral_withdrawal_limits_by_country",
                       "IMRS_DOWNLOAD", "IMRS_HSE_ATLAS_SOURCES",
                       "ECOATLAS_SOURCE", "OVERNIGHT", "REPO_SETUP",
                       "SITE_SKELETON", "DEPLOY_ALLOWLIST"]


def stage(rel, staged):
    src = os.path.join(ROOT, rel)
    if not os.path.isfile(src):
        print(f"::error::allowlisted file missing: {rel}")
        return False
    if any(x in rel for x in EXCLUDED_SUBSTRINGS):
        print(f"::error::excluded file in allowlist: {rel}")
        return False
    dst = os.path.join(OUT, rel)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copyfile(src, dst)
    staged.append(rel)
    return True


def main():
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)
    staged, ok = [], True
    for rel in ROOT_FILES + DOC_FILES + DATA_FILES:
        ok = stage(rel, staged) and ok
    for d in (ASSET_DIR, ATLAS_DIR):
        for name in sorted(os.listdir(os.path.join(ROOT, d))):
            rel = f"{d}/{name}"
            if os.path.isfile(os.path.join(ROOT, rel)):
                if any(x in rel for x in EXCLUDED_SUBSTRINGS):
                    continue  # repo-only (e.g. pressure atlas tables)
                ok = stage(rel, staged) and ok
    # Every published series file, from the site registry — and only
    # those (removed-scope series files are not in the registry).
    with open(os.path.join(ROOT, "data/registry.json"),
              encoding="utf-8") as fh:
        registry = json.load(fh)
    for ind in registry["indicators"]:
        if ind["series_file"] not in staged:
            ok = stage(ind["series_file"], staged) and ok
    # Static district pages (206 x 5) + full sitemap, generated in CI.
    sys.path.insert(0, os.path.join(ROOT, "scripts"))
    import build_static_districts
    n_static = build_static_districts.generate(OUT)
    staged.append(f"district/*.html ({n_static} generated)")
    staged.append("sitemap.xml (generated, 1036 urls)")
    with open(os.path.join(OUT, ".nojekyll"), "w") as fh:
        fh.write("")
    # Leak guard: nothing excluded may exist under the output.
    for dirpath, _dirs, files in os.walk(OUT):
        for name in files:
            rel = os.path.relpath(os.path.join(dirpath, name), OUT)
            if any(x in rel for x in EXCLUDED_SUBSTRINGS):
                print(f"::error::excluded file staged: {rel}")
                ok = False
    print(f"Staged {len(staged)} files into {OUT}")
    for rel in sorted(staged):
        print(" ", rel)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
