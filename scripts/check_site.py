#!/usr/bin/env python3
"""Ochiq EcoAtlas site checker. Exit 1 on any failure.

Checks: required files, JSON validity, 16 carry-over + 8 Phase 1 water
series published (24 on site) with temperature/PM2.5 excluded and LST
present, canonical-catalogue consistency (data/indicator_registry.json
is canonical; data/registry.json is the published site view;
data/water_phase1_hooks.json is status-only, all live), Phase 1 water
warnings carried in metadata/labels/notes (drinking % of apartments +
2020 break + placeholder zeros null, pressure/withdrawal/Plate XII
removed (ecological only), GSW v1.5 ever vs permanent, Aral series
not spliced + GSW window labelled, Aqueduct modelled basin), spot
values, five-language parity, names/boundaries, centred/mobile CSS,
no author credit, no stale "Phase 1 pending" text.
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FAIL = []


def check(cond, msg):
    print(("ok  " if cond else "FAIL") + " " + msg)
    if not cond:
        FAIL.append(msg)


def load(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as fh:
        return json.load(fh)


def text(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as fh:
        return fh.read()


WATER_IDS = ["surface_water_extent_share",
             "surface_water_permanent_share", "baseline_water_stress",
             "aral_sea_remaining_water_area_kravtsova_2005",
             "aral_sea_remaining_water_area_chang_2025",
             "aral_exposed_bed_area"]
REQUIRED = ["index.html", "aral.html", "data.html", "profile.html",
            "rankings.html",
            "assets/style.css", "assets/language.js", "assets/app.js",
            "data/district_names.json", "data/boundaries.geojson",
            "data/aral_rivers.json", "data/registry.json",
            "data/indicator_registry.json", "data/environment.csv",
            "data/water_phase1_hooks.json", "scripts/build_data.py",
            "scripts/stage_site.py", "scripts/build_manifest.py",
            "requirements.txt", "robots.txt", "sitemap.xml", "og.png",
            "docs/REPRODUCIBILITY.md", "docs/DEPLOY_ALLOWLIST.md",
            "data/manifest.json",
            "data/siat_water_withdrawal_national.csv",
            "data/siat_water_withdrawal_national.json",
            "data/gsw_district_surface_water.csv",
            "data/gsw_district_surface_water.json",
            "data/aqueduct_district_water_stress.csv",
            "data/aqueduct_district_water_stress.json",
            "data/aral_area_published.csv", "data/aral_area_published.json",
            "data/aral_gsw_window.csv", "data/aral_gsw_window.json",
            "data/climate_hazards_runtime.json",
            "data/aqueduct_runtime.json",
            "scripts/build_slim_runtime.py",
            "docs/WATER.md"]
for rel in REQUIRED:
    check(os.path.isfile(os.path.join(ROOT, rel)), f"exists {rel}")

registry = load("data/registry.json")
inds = registry["indicators"]
ids = [i["id"] for i in inds]
by_id = {i["id"]: i for i in inds}
EXCLUDED = {"temperature_current", "pm25_current",
            "pm25_exposure_population_weighted"}
check(len(inds) == 75, f"75 ecology+context indicators on site (got {len(inds)})")
check(len(ids) == len(set(ids)), "registry ids unique")
check("pm25_exposure_population_weighted" in ids, "PM2.5 included as ecological (2026-12-24)")
check(not (set(ids) & {"sewage_share","gas_share","hot_water_share","heating_share","drinking_water_provision_share"}), "socio-economic/housing amenities removed (ecology-only scope)")
check({"population_context","district_area_context"} <= set(ids), "population+area context present")
check("summer_lst_population_weighted" in ids, "LST included")
check(all(w in by_id and by_id[w]["theme"] == "water" for w in WATER_IDS),
      "6 Phase 1 water series registered under theme water (drinking/withdrawal removed by scope)")
check(registry["themes"] == ["water", "land", "air", "hazards", "biodiversity"],
      "five themes in switcher order")
check(registry["map_indicator"]["water"] == "surface_water_permanent_share", "landing water map defaults to permanent surface water")
check("flood_hazard_undefended_100y_area_share" in registry.get("map_options",{}).get("hazards",[]), "hazards map options IMRS flood")
check(not ({"irrigated_area_share_meier","river_network_density_grit","aral_west_east_water_area_cawater_september"} & set(ids)), "NC/no-licence IMRS series held off site")
check({"cams_dust_concentration_mean_annual_point","era5_precipitation_normal_1991_2020_point","landcover_rangeland_share_esri"} <= set(ids), "IMRS P1 ecological series on site")
for theme, mid in registry["map_indicator"].items():
    check(mid in ids, f"map indicator for {theme}: {mid}")
check("canonical" in registry.get("canonical_note", "")
      and "indicator_registry.json" in registry["canonical_note"],
      "registry.json carries canonical-registry note")
for m in inds:
    check(set(m["labels"]) >= {"uz-Latn", "uz-Cyrl", "kaa", "ru", "en"}
          and all(m["labels"].values()),
          f"{m['id']} labels in five languages")
    s = load(m["series_file"])
    if m["id"] == "aral_exposed_bed_area":
        check(s["record"]["ever_water_minus_seasonality_any_km2"] > 40000,
              "aral_exposed_bed_area window proxy value present")
    else:
        check(s["id"] == m["id"] and bool(s["values"]),
              f"{m['id']} series file has values")

full = load("data/indicator_registry.json")
carry = [i["indicator_id"] for i in full["indicators"]
         if i["status"] == "carry_over"]
published = [i["indicator_id"] for i in full["indicators"]
             if i["status"] == "published"]
check(len(carry) == 6 and set(carry) <= set(ids), "canonical ecological carry_over 6 on site")
check(len(published) == 69, "canonical published 69")
check(sorted(carry + published) == sorted(ids),
      "site registry == canonical carry_over + published")
check(not [i for i in full["indicators"]
           if i["status"] == "candidate_phase_1"],
      "no candidate_phase_1 left (all landed)")
check(full["counts"]["total_registered"] == 131 and full["counts"]["removed_scope"] == 26 and full["counts"]["removed_optimisation"] == 15 and full["counts"]["candidate_later"] == 13, f"canonical counts {full['counts']}")
check("canonical" in full.get("canonical_note", ""),
      "indicator_registry.json declares itself canonical")
check(any(i["indicator_id"]=="pm25_exposure_population_weighted" and i["status"]=="published" for i in full["indicators"]), "catalogue PM2.5 published ecological")
_canon = {i["indicator_id"]: i for i in full["indicators"]}
for _id, _m in by_id.items():
    _c = _canon[_id]
    check(_c.get("theme") == _m.get("theme")
          and _c.get("coverage") == _m.get("coverage")
          and _c.get("period") == _m.get("period")
          and _c.get("series_file") == _m.get("series_file"),
          f"{_id} canonical/site theme+coverage+period+series_file agree")
for i in full["indicators"]:
    if i["status"] == "published":
        check(set(i["definition"]) >= {"uz-Latn", "uz-Cyrl", "kaa", "ru", "en"}
              and all(i["definition"].values()),
              f"{i['indicator_id']} definition in five languages")
        check(i["series_file"] == by_id[i["indicator_id"]]["series_file"],
              f"{i['indicator_id']} series_file agrees site/canonical")

hooks = load("data/water_phase1_hooks.json")
check(hooks["status"] == "live", "water hooks manifest status live")
check(sorted(h["id"] for h in hooks["planned_series"]) == sorted(WATER_IDS),
      "hook ids == published water ids")
for h in hooks["planned_series"]:
    check(h["status"] == "live" and os.path.isfile(os.path.join(ROOT, h["file"])),
          f"hook {h['id']} live -> {h['file']}")
    check("values" not in h, f"hook {h['id']} carries no values (status only)")

# --- Phase 1 warnings must travel with the numbers ---
check("drinking_water_provision_share" not in by_id,
      "drinking-water provision removed by scope (lives on Ochiq Tuman)")
for _gone in ["data/water_drinking_water_provision_share.json",
              "data/siat_drinking_water.csv", "data/siat_drinking_water.json",
              "data/series/sewage_share.json", "data/series/gas_share.json",
              "data/series/hot_water_share.json",
              "data/series/heating_share.json"]:
    check(not os.path.isfile(os.path.join(ROOT, _gone)),
          f"removed-scope file deleted from repo: {_gone}")
_env = text("data/environment.csv")
check(all(x not in _env for x in
          ["sewage_share", "gas_share", "hot_water_share", "heating_share",
           "solid_waste_removed", "waste_to_recycling",
           "waste_collection_points"]),
      "environment.csv carries no removed-scope/optimisation rows")

check("water_withdrawal_by_sector" not in by_id
      and "water_withdrawal_total" not in by_id
      and os.path.isfile(os.path.join(
          ROOT, "data/water_water_withdrawal_by_sector.json")),
      "withdrawal removed from site, file retained in repo")

for wid, nukus in [("surface_water_extent_share", 4.4732),
                   ("surface_water_permanent_share", 1.653),
                   ("baseline_water_stress", 2.95372)]:
    s = load(by_id[wid]["series_file"])
    check(len(s["values"]) == 205 and "1714401+1714212" in s["values"],
          f"{wid}: 205 groups, Namangan combined")
    check(abs(s["values"]["1735401"][0] - nukus) < 1e-9,
          f"Nukus {wid} = {nukus}")
check("v1.5" in by_id["surface_water_extent_share"]["source"]
      and "1984" in by_id["surface_water_extent_share"]["period"],
      "GSW extent labelled v1.5 ever-water 1984-2024")
check(by_id["surface_water_permanent_share"]["period"] == "2022–2024",
      "GSW permanent labelled 2022-2024 epoch")
check(by_id["baseline_water_stress"]["spatial_support"]
      == "district_aggregated_modelled_basin"
      and "modelled" in by_id["baseline_water_stress"]["labels"]["en"],
      "Aqueduct labelled modelled basin")
aq = load("data/aqueduct_district_water_stress.json")
nuk = [r for r in aq["records"] if r["map_group"] == "1735401"][0]
check(nuk["bws_cat_dominant"] == 2, "Nukus Aqueduct dominant cat medium-high")

krav = load("data/water_aral_sea_remaining_water_area_kravtsova_2005.json")
chang = load("data/water_aral_sea_remaining_water_area_chang_2025.json")
check(krav["values"]["aral"][0] == 67100 and krav["values"]["aral"][-1] == 19370,
      "Kravtsova series 1957 67,100 -> 2003 19,370 km2")
check(chang["values"]["aral"][0] == 25722.76
      and chang["values"]["aral"][-1] == 7168.68,
      "Chang series 2000 25,722.76 -> 2019 7,168.68 km2")
check(krav["id"] != chang["id"], "Aral published series kept separate (not spliced)")
win = load("data/aral_gsw_window.json")["record"]
check(abs(win["ever_water_minus_seasonality_any_km2"] - 45127.477) < 0.01
      and abs(win["seasonality_permanent12_km2"] - 5810.121) < 0.01,
      "GSW window exposed proxy 45,127 / permanent 5,810 km2")
check(by_id["aral_exposed_bed_area"]["spatial_support"] == "aral_window_context",
      "exposed bed badge is Aral+delta window, not sea-only")

app = text("assets/app.js")
for needle, msg in [
        ("aralChartSvg", "Aral plate published-series chart"),
        ("aral_gsw_window.json", "Aral plate GSW window metrics"),
        ("aqueduct_runtime.json", "Aqueduct dominant category (slim runtime)"),
        ("CAT_KEYS", "modelled-basin category labels"),
        ("map_options", "landing water map selector"),
        ("combined_namangan", "combined Namangan badge"),
        ("note_key", "per-indicator warning notes rendered")]:
    check(needle in app, f"front end: {msg}")
check("m.rankable === false ? null : rankOf" in app,
      "rankable:false series are not ranked (modelled basin/NEX/point)")
_nr = {i["id"] for i in inds if i.get("rankable") is False}
check({"baseline_water_stress", "flood_risk_score"} <= _nr
      and all(i in _nr for i in ids if i.endswith("_nex"))
      and all(i["id"] in _nr for i in inds
              if i["spatial_support"] == "point_station"),
      f"flood-risk + coarse NEX + point series not ranked ({len(_nr)})")
check("point_map_note" in app and '["point_map_note",' in text("assets/language.js")
      and '["note_esri_residual",' in text("assets/language.js"),
      "point-choropleth + Esri residual notes in five languages")
check(all(by_id[i].get("note_key") == "note_esri_residual"
          for i in ids if i.endswith("_esri")),
      "all 6 ecological Esri series carry the residual note (6 of 9 classes)")
_th = {"water", "land", "air", "hazards", "biodiversity"}
_prof = {i["id"] for i in inds
         if (i["theme"] in _th or set(i.get("also_in") or []) & _th)
         and i.get("show_in_profile") != False} | {
         "population_context", "district_area_context"}
check(len(_prof) == 42 and registry["counts"]["in_district_profile"] == 42
      and registry["counts"]["not_in_district_profile"] == 33,
      "honest counts: 75 on site, 42 in district profile, 33 elsewhere")

names = load("data/district_names.json")
check(len(names["districts"]) == 206 and len(names["regions"]) == 14,
      "206 districts / 14 regions")
check(all(d["name_kaa_lat"] is None for d in names["districts"]),
      "Karakalpak district names unsourced -> Uzbek fallback (never invented)")
geo = load("data/boundaries.geojson")
check(len(geo["features"]) == 205, "205 boundary map groups")
check(any("+" in f["properties"]["map_group"] for f in geo["features"]),
      "combined Namangan group present")
aral = load("data/aral_rivers.json")
check(bool(aral["aral"]["water"]) and bool(aral["aral"]["dry"])
      and bool(aral["rivers"]["amu"]) and bool(aral["rivers"]["syr"]),
      "Aral water/dry rings + Amu/Syr lines present")

lang_js = text("assets/language.js")
rows = re.findall(r'^\["([a-z0-9_]+)",', lang_js, re.M)
check(len(rows) == len(set(rows)) and len(rows) >= 100,
      f"language rows unique ({len(rows)} keys)")
for code in ['"uz"', '"uz-Cyrl"', '"kaa"', '"ru"', '"en"']:
    check(code in lang_js, f"language {code} offered")
for key in ["geo_district_aggregated_modelled_basin", "geo_aral_window_context",
            "note_drinking", "note_surface_extent", "note_surface_permanent",
            "note_baseline_stress",
            "note_aral_published", "note_aral_window", "aral_chart_title",
            "aral_window_title", "cat_extreme"]:
    check(f'["{key}",' in lang_js, f"language key {key}")
for m in inds:
    if m.get("note_key"):
        check(f'["{m["note_key"]}",' in lang_js,
              f"{m['id']} note_key {m['note_key']} translated")
    check(f'["geo_{m["spatial_support"]}",' in lang_js,
          f"{m['id']} geography badge translated")

css = text("assets/style.css")
check("h1,h2,h3{text-align:center" in css, "centred titles")
check("overflow-x:hidden" in css and "@media(max-width:700px)" in css,
      "mobile no-overflow guards")
for page in ["index.html", "aral.html", "data.html"]:
    html = text(page)
    check('name="viewport"' in html and "assets/app.js" in html
          and "assets/language.js" in html, f"{page} shell wired")
check("?soato=" in app and "locator" in app, "profile ?soato= + locator")
check("sobirbe.github.io/ochiq-tuman" in app,
      "temperature/PM2.5 link out to Ochiq Tuman")
site_text = "".join(text(p) for p in
                    ["index.html", "aral.html", "data.html",
                     "assets/app.js", "assets/language.js",
                     "assets/report.js"])
check("Sobir" not in site_text, "no author credit on the site")
for stale in ["lands in Phase 1", "pending_phase1", "No numbers here yet",
              "16 published series", "Catalogue of 16"]:
    check(stale not in site_text, f"no stale text: {stale!r}")
for doc in ["README.md", "docs/METHODS.md", "docs/SITE_SKELETON.md"]:
    check("canonical" in text(doc), f"{doc} states canonical registry")

# Rename guard (2026-12-23): Ochiq EcoAtlas everywhere user-facing;
# old name only as former-name note in README/version/ROADMAP.
check('"Oçiq EcoAtlas", "Очиқ EcoAtlas", "Ashıq EcoAtlas", "Открытый EcoAtlas", "Ochiq EcoAtlas"' in lang_js,
      "site_name Oçiq (uz) / Ochiq (en) EcoAtlas in five languages")
check("Ochiq Iqlim" not in site_text and "ochiq-iqlim" not in site_text,
      "no old brand in site files")
check("SOATO code" not in lang_js and "SOATO kodi" not in lang_js,
      "search placeholder carries no SOATO code")
ver = load("version.json")
check(ver["repository"].endswith("/ochiq-ecoatlas")
      and ver["site"].endswith("/ochiq-ecoatlas/")
      and "Pages setup pending" not in ver["status"],
      "version.json new repo/site, live status")

# Atlas-cover redesign guard (approved wireframe 2026-12-24): deletion
# list stays deleted, plain chrome/themes, locator v5, contents plates.
for gone in ["hookbox", "waterHookBox", "phase1_water", "air_future",
             "map_click_hint", 'class="cards"', 'class="tile"',
             'T("headline")', "loc-region-cap", "loc-district-cap",
             '["index.html", "home"]', '["aral.html", "atlas"]']:
    check(gone not in app, f"redesign deletion stays gone: {gone}")
for needle, msg in [
        ('[["plates.html", "plates"], ["rankings.html", "rankings"],', "chrome nav Plates + Rankings + Data"),
        ('class="mapcontrols"', "landing map controls (v1.0)"),
        ('class="contents"', "plates contents page"),
        ('plate-map-', "one map per plate"),
        ('class="context" id="tiles"', "profile context strip"),
        ('"population_context", "district_area_context"', "context pop+area"),
        ('<details><summary>', "indicator details behind tap"),
        ('class="rows"', "indicator rows not cards")]:
    check(needle in app, f"redesign: {msg}")
check("🇺🇿" not in lang_js and '"QAA"' in lang_js, "language row plain codes, no flags")
check("background:#15344e" not in css and ".themes button[aria-pressed" in css
      and "border-bottom-color:#5b9bd5" in css, "no dark header/pills; plain theme row")
check(".mapframe{max-width:980px" in css
      and ".mapframe svg{border" not in css,
      "landing map large, no beige box (locator boxes framed)")
check(ver["version"] == "1.0.0", "version 1.0.0 no per-indicator sources")

# Locator v5 guard (2026-12-25, Ochiq Tuman contract): small
# nation box top-left, region box top-right, names centred between,
# enlarged district below, muted labelled neighbours, no caption
# under the district panel.
for needle, msg in [
        ('class="locator-v5"', "locator v5 grid"),
        ('class="loc-nation"', "nation box top-left"),
        ('class="loc-names"', "names centred between boxes"),
        ('class="loc-region"', "region box top-right"),
        ('class="loc-district"', "district enlarged below"),
        ('T("nation")', "nation caption five languages"),
        ("loc-district-dot", "district orange dot on nation box"),
        ("locator-context-label", "enclave context labelled"),
        ("neighbour-label", "neighbour district labels"),
        ("neighbour-region-label", "neighbour region labels"),
        ("placed.length >= 12", "neighbour label collision dropping")]:
    check(needle in app, f"locator v5: {msg}")
order = [app.index(x) for x in ['class="loc-nation"', 'class="loc-names"',
                                 'class="loc-region"', 'class="loc-district"']]
check(order == sorted(order), "locator v5 order nation/names/region/district")
# District hover/focus in enlarged panel (2026-12-25): enlarged
# around centroid, larger label, others muted, keyboard selectable.
for needle, msg in [
        ("loc-hoverable", "hoverable district polygons"),
        ("scale(1.07)", "hover enlarges a little around centroid"),
        ("loc-hover-label", "larger hover label"),
        ("has-hover", "others muted on hover"),
        ('addEventListener("focus"', "focus activates hover state"),
        ('e.key === "Enter"', "keyboard selects district")]:
    check(needle in app, f"locator hover: {msg}")
check(".locator-v5 path.loc-hovered{" in css
      and ".loc-hover-label{" in css
      and "opacity:.5" in css,
      "locator hover CSS lift + larger label + muted rest")
check('id="loc-district" viewBox="0 0 1000 580" role="group" aria-label="${esc(title)}"></svg><div class="loc-tooltip" id="loc-tooltip" hidden></div></figure>'
      in app, "no caption under district panel, tooltip overlay only")
check(".locator-v5{display:grid;grid-template-columns:minmax(0,20%)" in css
      and ".neighbour-label{" in css,
      "locator v5 CSS grid + neighbour labels")

# Neighbour interactivity guard (v0.8.3): hover/focus/first-tap
# tooltip with dated PM2.5 + July temperature + population, visible
# Open link, same-language same-context navigation (profile ->
# profile, report -> report, static -> static), keyboard + aria.
for needle, msg in [
        ("LOC_TIP_IDS", "neighbour headline ids"),
        ('"pm25_exposure_population_weighted"', "tooltip PM2.5"),
        ('"chelsa_temperature_july_1981_2010"', "tooltip July temperature"),
        ('"population_context"', "tooltip population context"),
        ("neighbourTip", "neighbour tooltip builder"),
        ("loadNeighbourTips", "neighbour headlines lazy-loaded"),
        ("locatorUrl", "context-aware locator navigation"),
        ("report=analytical&lang=${LANG}", "report neighbours stay in report"),
        ('locatorContext === "report"', "report context tracked"),
        ("loc-tip-open", "visible Open link in tooltip"),
        ('matchMedia("(hover: none)")', "touch first-tap detection"),
        ("first tap shows the tooltip", "touch first tap documented"),
        ('setAttribute("aria-label", full)', "aria-label carries headlines")]:
    check(needle in app, f"neighbour: {msg}")
check('drawLocator(code, REGION, "report")' in text("assets/report.js"),
      "neighbour: report locator in report context")
for needle, msg in [
        (".loc-tooltip{", "tooltip CSS"),
        (".loc-tooltip .loc-tip-open{", "tooltip Open link CSS"),
        ("a.loc-neighbour,.locator-v5 a[class^=\"ln\"]{cursor:pointer}", "neighbour cursor pointer"),
        ("transform:scale(1.07)", "static neighbour hover enlarge"),
        ("@media print{.loc-tooltip{display:none!important}}",
         "tooltip hidden in print")]:
    check(needle in css, f"neighbour CSS: {msg}")
_loc_js = text("assets/locator.js")
for needle, msg in [
        ("a.loc-neighbour", "static neighbour links wired"),
        ("dataset.tip", "static tooltip headlines read"),
        ("first tap shows info, second tap navigates",
         "static touch first-tap documented"),
        ("loc-hover-label", "static larger hover label"),
        ("has-hover", "static rest muted on hover")]:
    check(needle in _loc_js, f"neighbour static JS: {msg}")
for key in ["loc_july_temp", "loc_open", "loc_tap_again"]:
    check(f'"{key}"' in lang_js, f"neighbour language key {key}")
check("neighbour_interactivity" in ver
      and "v0.9.1 citations" in ver["status"]
      and "optimisation_v090" in ver and "citations_v091" in ver,
      "version.json neighbour interactivity + v0.9.1 citations status")

# Plate IX climate-risk hazards guard (v0.6.0): five IMRS/HSE hazards,
# hazard-only; scenario switch only where open data exists (baseline,
# SSP2-4.5, SSP5-8.5; SSP1-2.6 a stated gap, never a view);
# glacier/dust/flood baseline-only with gap notes; adaptation rating
# linked to Ochiq Tuman on every hazard; five languages.
hz = load("data/climate_hazards.json")
check(hz["version"] == "0.6.0" and hz["district_groups"] == 205,
      "hazard plate version/groups")
check(hz["scenarios_published"] == ["baseline", "ssp245", "ssp585"]
      and "not published" in hz["ssp126"],
      "hazard scenarios baseline/SSP2-4.5/SSP5-8.5, SSP1-2.6 gap")
check("1981-2010" in hz["book_difference"]
      and "1995-2014" in hz["book_difference"],
      "hazard ensemble/baseline difference vs book stated")
HAZARDS = ["precip_agriculture", "glacier_runoff", "dust_storms",
           "flood_extreme_precip", "heat_waves"]
check(sorted(hz["hazards"]) == sorted(HAZARDS), "five hazards present")
geo_groups = {f["properties"]["map_group"] for f in geo["features"]}
for hid in HAZARDS:
    h = hz["hazards"][hid]
    for view, data in h["views"].items():
        vals = data["values"]
        check(set(vals) == geo_groups,
              f"{hid}/{view}: values for all 205 groups")
        check(all(v is None or 0 <= v <= 100 for v in vals.values())
              and sum(v is not None for v in vals.values()) == 205,
              f"{hid}/{view}: index 0-100, complete")
        check(bool(data["components"]),
              f"{hid}/{view}: raw components shipped")
    check("ssp126" not in h["views"], f"{hid}: no SSP1-2.6 view")
for hid in ["precip_agriculture", "heat_waves"]:
    check(sorted(hz["hazards"][hid]["views"])
          == ["baseline", "ssp245", "ssp585"],
          f"{hid}: SSP2-4.5/SSP5-8.5 views from open data")
for hid in ["glacier_runoff", "dust_storms", "flood_extreme_precip"]:
    h = hz["hazards"][hid]
    check(sorted(h["views"]) == ["baseline"] and h["scenario_data"] == []
          and len(h.get("gap", "")) > 40,
          f"{hid}: baseline only, gap stated, no fake scenario")
check(hz["hazards"]["heat_waves"]["views"]["ssp585"]
      ["summer_tasmax_change_c"]["1735401"] is not None,
      "heat SSP5-8.5 tasmax change present (Nukus)")
for needle, msg in [
        ('id="plate-9"', "plate IX section"),
        ('href="#plate-9"', "plate IX in contents"),
        ("data/climate_hazards_runtime.json", "hazard slim runtime loaded"),
        ("drawHazardMap", "hazard choropleth"),
        ('data-hzview="${view}"', "scenario switch buttons"),
        ('["ssp245", "SSP2-4.5"]', "SSP2-4.5 view offered"),
        ('["ssp585", "SSP5-8.5"]', "SSP5-8.5 view offered"),
        ("hazard_current_only", "baseline-only hazards labelled in SSP views"),
        ("hazard_ssp126_gap", "SSP1-2.6 gap note rendered"),
        ("hazard_top", "top districts per hazard"),
        ("?sector=environment&amp;lang=${TUMAN_LANG}#imrs-rating",
         "adaptation rating deep link to Ochiq Tuman #imrs-rating"),
        ("hazard_adaptation", "adaptation link label five languages")]:
    check(needle in app, f"plate IX: {msg}")
check('"ssp126"' not in app and '["ssp126"' not in app,
      "no SSP1-2.6 view/button in front end (gap text only)")
check(app.count("hazard_adaptation") >= 1
      and "?sector=environment&amp;lang=${TUMAN_LANG}#imrs-rating" in app
      and "?sector=environment&amp;lang=${LANG}\">" not in app,
      "adaptation link carries sector + language + #imrs-rating anchor")
for key in ["plate_climate_risk", "hazard_intro", "hazard_baseline",
            "hazard_top", "hazard_current_only", "hazard_ssp126_gap",
            "hazard_adaptation", "hz_precip", "hz_precip_src",
            "hz_glacier", "hz_glacier_src", "hz_dust", "hz_dust_src",
            "hz_flood", "hz_flood_src", "hz_heat", "hz_heat_src"]:
    check(f'["{key}",' in lang_js, f"plate IX language key {key}")
check(os.path.isfile(os.path.join(ROOT, "docs/CLIMATE_HAZARDS.md"))
      and os.path.isfile(os.path.join(
          ROOT, "scripts/build_climate_hazards.py")),
      "hazard docs + build script shipped")
check(".hazard{" in css, "hazard article CSS (mobile inherits plate)")

# Plates X-XII guard (v0.7.0, renumbered 2026-12-26): CHELSA Jan/Jul
# normals (CC0, district means, 1981-2010 baseline stated, not ERA5
# 1991-2020), G3P groundwater national context only (no district
# values, book basin rate cited), Koeppen/ecoregion names categorical
# with five-language labels. Former Plate XII solar/wind removed.
V07 = ["chelsa_temperature_january_1981_2010",
       "chelsa_temperature_july_1981_2010",
       "chelsa_precipitation_january_1981_2010",
       "chelsa_precipitation_july_1981_2010",
       "groundwater_storage_anomaly_g3p",
       "koppen_geiger_dominant_class_1991_2020",
       "koppen_geiger_dominant_class_2041_2070_ssp245",
       "ecoregion_dominant_name"]
check(set(V07) <= set(ids), "v0.7.0 ecological series on site (8)")
for sid in V07:
    s7 = load(by_id[sid]["series_file"])
    if sid == "groundwater_storage_anomaly_g3p":
        check(list(s7["values"]) == ["1700"]
              and by_id[sid]["spatial_support"] == "national_context",
              "groundwater national context only, no district values")
    else:
        check(len(s7["values"]) == 205, f"{sid}: 205 district groups")
jan = load(by_id["chelsa_temperature_january_1981_2010"]["series_file"])["values"]
jul = load(by_id["chelsa_temperature_july_1981_2010"]["series_file"])["values"]
check(-12 < min(jan.values()) and max(jan.values()) < 8,
      f"CHELSA January district means plausible ({min(jan.values()):.1f}..{max(jan.values()):.1f} C)")
check(12 < min(jul.values()) and max(jul.values()) < 35,
      f"CHELSA July district means plausible ({min(jul.values()):.1f}..{max(jul.values()):.1f} C)")
check("1981" in by_id["chelsa_temperature_january_1981_2010"]["source"]
      and "ERA5 1991" in by_id["chelsa_temperature_january_1981_2010"]["source"],
      "CHELSA baseline difference vs ERA5 stated in source")
gw = load("data/groundwater_g3p.json")
check(gw["months"][0] == "2002-04" and gw["months"][-1] == "2023-09"
      and len(gw["monthly_anomaly_mm"]) == len(gw["months"]),
      "G3P monthly anomaly 2002-04..2023-09")
check(abs(gw["trend_2003_2022_mm_per_year"] - (-3.02)) < 0.005
      and abs(gw["trend_se_mm_per_year"] - 0.26) < 0.005
      and "5.2" in gw["book_comparison"]
      and "250 km" in gw["method"] and "209 of 240" in gw["method"],
      f"G3P calendar trend -3.02+-0.26 ({gw['trend_2003_2022_mm_per_year']} mm/yr), book basin rate + resolution stated")
# Recompute calendar-time OLS from shipped months (index time was the
# v0.7.0 bug: it compressed 31 missing GRACE months -> -3.58).
_sel = [(lab, v) for lab, v in zip(gw["months"], gw["monthly_anomaly_mm"])
        if 2003 <= int(lab[:4]) <= 2022]
check(len(_sel) == 209, "G3P 209 of 240 months present 2003-2022")
_X = [[1.0, ((int(l[:4]) - 2003) * 12 + int(l[5:7]) - 1) / 12.0]
      + [1.0 if int(l[5:7]) == m else 0.0 for m in range(2, 13)]
      for l, _ in _sel]
_y = [v for _, v in _sel]
_n = len(_X[0])
_A = [[sum(_X[k][i] * _X[k][j] for k in range(len(_X))) for j in range(_n)]
      for i in range(_n)]
_b = [sum(_X[k][i] * _y[k] for k in range(len(_X))) for i in range(_n)]
_M = [row[:] + [1.0 if i == j else 0.0 for j in range(_n)] + [_b[i]]
      for i, row in enumerate(_A)]
for _col in range(_n):
    _piv = max(range(_col, _n), key=lambda r: abs(_M[r][_col]))
    _M[_col], _M[_piv] = _M[_piv], _M[_col]
    _d = _M[_col][_col]; _M[_col] = [x / _d for x in _M[_col]]
    for _r in range(_n):
        if _r != _col and _M[_r][_col]:
            _f = _M[_r][_col]
            _M[_r] = [x - _f * z for x, z in zip(_M[_r], _M[_col])]
_beta = [_M[i][-1] for i in range(_n)]
_res = [_y[k] - sum(_X[k][j] * _beta[j] for j in range(_n))
        for k in range(len(_y))]
_s2 = sum(r * r for r in _res) / (len(_y) - _n)
_se = (_s2 * _M[1][_n + 1]) ** 0.5
check(abs(_beta[1] - gw["trend_2003_2022_mm_per_year"]) < 0.01
      and abs(_se - gw["trend_se_mm_per_year"]) < 0.01,
      f"G3P trend recomputes calendar OLS ({_beta[1]:.2f}+-{_se:.2f})")
check("Calendar time, NOT observation index" in
      text("scripts/build_imrs_plates_v07.py"),
      "G3P build script uses calendar time")
kop = load(by_id["koppen_geiger_dominant_class_1991_2020"]["series_file"])["values"]
check(set(kop.values()) <= {"BWh", "BWk", "BSh", "BSk", "Csa", "Dsa", "Dsb", "Dsc", "ET"},
      f"Koeppen dominant classes within book legend 9 ({sorted(set(kop.values()))})")
eco = load(by_id["ecoregion_dominant_name"]["series_file"])["values"]
check(len(set(eco.values())) == 6, "6 ecoregions dominate some district")
for needle, msg in [
        ('"plate-10"', "plate X section"),
        ('id="plate-11"', "plate XI groundwater section"),
        ('"plate-12"', "plate XII zones section (renumbered)"),
        ("drawCategorical", "categorical choropleth"),
        ("gwChartSvg", "groundwater chart"),
        ("data/groundwater_g3p.json", "groundwater data loaded"),
        ("isCategorical", "categorical profile guard (no rank/median)"),
        ("KOPPEN_COLOURS", "fixed Koeppen colours")]:
    check(needle in app, f"plates X-XII: {msg}")
for key in ["plate_climate_normals", "normals_intro", "plate_groundwater",
            "gw_intro", "gw_trend", "gw_book",
            "plate_zones", "zones_intro",
            "kop_BWh", "kop_BWk", "kop_BSh", "kop_BSk", "kop_Csa",
            "kop_Dsa", "kop_Dsb", "kop_Dsc", "kop_ET",
            "eco_alai", "eco_badghyz", "eco_north_desert", "eco_riparian",
            "eco_south_desert", "eco_gissaro", "eco_pamir", "eco_tianshan"]:
    check(f'["{key}",' in lang_js, f"plates X-XII language key {key}")
check(os.path.isfile(os.path.join(ROOT, "docs/IMRS_PLATES_V07.md"))
      and os.path.isfile(os.path.join(
          ROOT, "scripts/build_imrs_plates_v07.py")),
      "v0.7.0 docs + build script shipped")



# --- Critical-review fixes 2026-12-25 (batches 2-4) ---
check(not [i for i in full["indicators"] if i.get("licence") == "see source"],
      "no 'see source' licences left (11 resolved)")
_lic = text("LICENSE-DATA.md")
for _needle in ["Carve-outs", "non-commercial educational",
                "not licensed for reuse", "WIPO Mediation",
                "open-meteo.com", "Global Solar Atlas"]:
    check(_needle in _lic, f"LICENSE-DATA carve-out: {_needle}")
check("open-meteo.com" in app and "globalsolaratlas.info" not in app
      and "unep_attribution" in app and "unep_attribution_short" in app,
      "attribution on site: Open-Meteo + UNEP short/full, no solar (Plate XII removed)")
from collections import Counter as _Counter
_sc = _Counter(i.get("scope_class") for i in inds)
check(_sc == {"ecological": 70, "allowed_context": 5},
      f"scope_class counts {dict(_sc)}")
for _doc in ["README.md", "docs/METHODS.md", "docs/GAPS.md", "CITATION.cff"]:
    _t = text(_doc)
    check("PM2.5 is excluded" not in _t and "excluded by design" not in _t
          and "air temperature and PM2.5 excluded" not in _t,
          f"{_doc} scope restated (temp context, PM2.5 ecological)")
check("cropland share" in text("docs/CLIMATE_HAZARDS.md")
      and "exposure component" in text("assets/language.js"),
      "Plate IX cropland exposure component labelled")
check("50.1%" in text("docs/IMRS_ATLAS_PAGES.md")
      and "Internal research notes" in text("docs/IMRS_ATLAS_PAGES.md"),
      "IMRS notes internal flag + urban-share 50.1% correction")
for _page in ["index.html", "plates.html", "rankings.html", "data.html", "aral.html"]:
    _h = text(_page)
    check("og:image" in _h and "twitter:card" in _h
          and 'hreflang="uz-Cyrl"' in _h and 'hreflang="kaa"' in _h
          and "?v=1.0.0" in _h, f"{_page} og/twitter/hreflang/cache-bust")
check("Atlas plates" in text("plates.html")
      and "Aral Sea atlas plate" not in text("plates.html"),
      "plates.html title fixed (not Aral copy-paste)")
check("Sitemap:" in text("robots.txt")
      and text("sitemap.xml").count("<url>") == 5,
      "robots.txt + sitemap.xml (5 pages, hreflang alternates)")
check(":focus-visible" in css and "#8899aa" not in css
      and "min-height:32px" not in css and "min-height:36px" not in css,
      "focus outline visible, AA greys, 44px targets")
check("wireMapPaths" in app and 'setAttribute("tabindex", "0")' in app
      and 'role="group"' in app,
      "map district picking keyboard-operable")
check('const BUILD = "1.0.0"' in app and '"v=" + BUILD' in app,
      "data cache-busting BUILD version")
check("uz-Latn-UZ" in app and "uz-Cyrl-UZ" in app,
      "number locales per language (not ru-RU for all)")
check("TUMAN_LANG" in app and 'LANG === "uz-Cyrl" ? "cy"' in app,
      "Tuman links use lang=cy alias")
check('l === "uz-Latn"' in lang_js, "lang=uz-Latn alias accepted")
import subprocess as _sp, tempfile as _tf, hashlib as _hl
with _tf.TemporaryDirectory() as _td:
    _out = os.path.join(_td, "_site")
    _r = _sp.run([sys.executable, os.path.join(ROOT, "scripts/stage_site.py"),
                  _out], capture_output=True, text=True)
    check(_r.returncode == 0, "stage_site.py allowlist staging succeeds")
    for _gone in ["docs/IMRS_ATLAS_PAGES.md", "docs/ECOATLAS_SOURCE.md",
                  "data/series/sewage_share.json",
                  "data/siat_drinking_water.json",
                  # v0.9.0 unstaged duplicates + removed series
                  "data/gsw_district_surface_water.json",
                  "data/water_phase1_hooks.json",
                  "data/unep_atlas2025_built_up_area_region.csv",
                  "data/aral_area_published.json",
                  "data/series/solid_waste_removed.json",
                  "data/series/crop_rice_harvested_area_share_cropgrids.json",
                  "data/series/built_volume_total_ghsl.json",
                  "data/series/hydropower_operating_plant_count.json",
                  "data/atlas/table05_built_up_area_region.csv",
                  "data/atlas/table07_aral_withdrawal_limits_by_country.csv",
                  "data/series/solar_pv_potential.json",
                  "data/series/built_up_share_ghsl.json",
                  "data/water_water_withdrawal_by_sector.json"]:
        check(not os.path.isfile(os.path.join(_out, _gone)),
              f"not deployed: {_gone}")
    for _kept in ["index.html", "rankings.html", "robots.txt", "sitemap.xml", "og.png",
                  "assets/report.js", "docs/REPORT.md", "CHANGELOG.md",
                  "docs/METHODS.md", "docs/REPRODUCIBILITY.md",
                  "data/registry.json", "data/manifest.json",
                  "data/climate_hazards.json",
                  "data/climate_hazards_runtime.json",
                  "data/aqueduct_district_water_stress.json",
                  "data/aqueduct_runtime.json",
                  "data/atlas/table11_12_cropland_primary_production_degradation_by_region.csv",
                  "data/atlas/provenance.json"]:
        check(os.path.isfile(os.path.join(_out, _kept)),
              f"deployed: {_kept}")
_man = load("data/manifest.json")
_bad = []
for _e in _man["files"]:
    _data = open(os.path.join(ROOT, _e["path"]), "rb").read()
    if len(_data) != _e["bytes"] or _hl.sha256(_data).hexdigest() != _e["sha256"]:
        _bad.append(_e["path"])
check(_man["version"] == "1.0.0", "manifest version 1.0.0 (regenerated)")
check(not _bad, f"manifest sha256 verifies ({len(_man['files'])} files)"
      + (f" bad={_bad[:3]}" if _bad else ""))
check("cannot rebuild every" in text("docs/REPRODUCIBILITY.md")
      and "numpy==" in text("requirements.txt"),
      "reproducibility limits stated + pinned requirements")


# --- Mobile + legend localisation fixes 2026-12-25 ---
# Sobir's Uzbek mobile screenshot showed the land legend in English
# ("99,1 % land degraded"), the search placeholder clipped and the
# title crowded/clipped. Every registry unit must have a five-language
# UNITS label (legend/card/tooltip/data centre never fall back to the
# English registry string), period words in captions are localised,
# and the mobile CSS keeps title + placeholder fully visible.
_units_block = app[app.index("const UNITS = {"):app.index("const unitLabel")]
_units = {}
for _k, _v in re.findall(r'^\s*"([^"]+)": \[([^\]]*)\],?$', _units_block, re.M):
    _units[_k] = re.findall(r'"([^"]*)"', _v)
check(len(_units) >= 30, f"UNITS table parsed ({len(_units)} units)")
for _u in sorted({i["unit"] for i in inds}):
    check(_u in _units and len(_units[_u]) == 5 and all(_units[_u]),
          f"unit localised in five languages: {_u!r}")
check(_units.get("% land degraded", [""])[0] == "% (degradatsiyalangan yer)",
      "land-degradation legend unit Uzbek, not English")
check(_units.get("people", [""])[0] == "kişi"
      and _units.get("people", ["", "", "", ""])[3] == "человек",
      "population unit localised (was 'people' on Uzbek profile)")
for _needle, _msg in [
        ('placeholder="${esc(T("search_ph_short"))}"',
         "short search placeholder (full text as aria-label)"),
        ('aria-label="${esc(T("search_ph"))}"',
         "full search instruction kept for assistive tech"),
        ('trendSvg(points(s, geoCode), unitLabel(m),',
         "trend chart unit localised, not raw registry unit"),
        ('T("hazard_index")', "hazard legend index label localised"),
        ('T("aral_chang_legend")', "Aral chart legend 'et al.' localised"),
        ('unitLabel({unit: "mm"})', "groundwater chart mm localised"),
        ('degradatsiyalangan yer', "Uzbek degraded-land unit present")]:
    check(_needle in app, f"legend i18n: {_msg}")
check(app.count('T("no_data")') >= 5,
      "no-data legend swatch on landing, plates and extra plates")
for _key in ["search_ph_short", "hazard_index", "aral_kravtsova_legend",
             "aral_chang_legend"]:
    check(f'["{_key}",' in lang_js, f"mobile/legend language key {_key}")
_short = re.search(r'\["search_ph_short",([^\]]*)\]', lang_js, re.S)
_short_vals = re.findall(r'"([^"]*)"', _short.group(1)) if _short else []
check(len(_short_vals) == 5 and all(0 < len(v) <= 24 for v in _short_vals),
      f"short placeholders fit mobile in five languages {_short_vals}")
for _word in ["taxminan", "oyna", "modellaştirilgan"]:
    check(_word in app, f"period word localised in captions: {_word}")
check("p.length > 40" in app,
      "long English method periods shortened to year span in captions")
for _needle, _msg in [
        ("text-overflow:ellipsis", "search placeholder ellipsis guard"),
        ("input::placeholder", "search placeholder styled"),
        ("h1{font-size:clamp(30px,9.5vw,38px)",
         "mobile title sized to fit, not clipped"),
        ("@media(max-width:380px)", "small-phone title/chrome guard"),
        ("overflow-wrap:break-word;line-height:1.15",
         "titles wrap between words with visible line box"),
        (".legend{display:inline-block;max-width:100%",
         "legend wraps inside viewport")]:
    check(_needle in css, f"mobile CSS: {_msg}")

# --- Uzbek Latin orthography guard (v0.7.5, Law ZRU-1184) ---
# No Oʻ/Gʻ/Sh/Ch (any apostrophe variant, either case) may remain in
# Uzbek Latin display strings, outside the documented exceptions in
# scripts/uz_latn.py (CHELSA, Chang, UNEP title "Change", BSh code,
# Qaraqalpaqsha, English fragments in registry definitions).
# Karakalpak/Russian/English/Uzbek-Cyrillic strings are not scanned.
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from uz_latn import convert as _uz_convert, violations as _uz_violations  # noqa: E402

check(_uz_convert("O‘zbekiston shahar cho‘l G‘arbiy ma’lumot")
      == "Özbekiston şahar çöl Ğarbiy maʼlumot",
      "uz_latn convert: Ö/Ğ/Ş/Ç + tutuq ʼ")
check(_uz_convert("Chang va boshq. CHELSA BSh Atlas of Environmental Change")
      == "Chang va boşq. CHELSA BSh Atlas of Environmental Change",
      "uz_latn convert: documented exceptions untouched")
check(_uz_convert("Chang bo‘ronlari") == "Çang böronlari",
      "uz_latn convert: dust chang -> çang (surname only in citation)")
check(_uz_convert("dengiz yangi") == "dengiz yangi",
      "uz_latn convert: ng spelling unchanged")

_uz_bad = []


def _uz_scan(label, value):
    if isinstance(value, str) and _uz_violations(value):
        _uz_bad.append(f"{label}: {value[:70]!r}")


_rows_block = lang_js[lang_js.index("const ROWS = ["):]
_rows_block = _rows_block[:_rows_block.index("\n];")]
_lits = re.findall(r'"([^"\\]*)"', _rows_block)
check(len(_lits) % 6 == 0, f"language ROWS parse for orthography ({len(_lits)} strings)")
for _i in range(0, len(_lits), 6):
    _key, _uz, _kaa = _lits[_i], _lits[_i + 1], _lits[_i + 3]
    if _key != "kaa_names_note":  # Karakalpak text, kaa-only display
        _uz_scan(f"language.js {_key} uz", _uz)
    if _key.startswith("eco_"):  # kaa column = Uzbek Latin fallback
        _uz_scan(f"language.js {_key} kaa-fallback", _kaa)


def _uz_walk(label, obj):
    if isinstance(obj, dict):
        _uz_scan(label + " uz-Latn", obj.get("uz-Latn"))
        _uz_scan(label + " name_uz_lat", obj.get("name_uz_lat"))
        for _v in obj.values():
            _uz_walk(label, _v)
    elif isinstance(obj, list):
        for _x in obj:
            _uz_walk(label, _x)


for _rel in ["data/registry.json", "data/indicator_registry.json",
             "data/district_names.json",
             "data/aqueduct_district_water_stress.json",
             "data/gsw_district_surface_water.json"]:
    _uz_walk(_rel, load(_rel))
import csv as _csv, io as _io  # noqa: E402
for _rel in ["data/aqueduct_district_water_stress.csv",
             "data/gsw_district_surface_water.csv"]:
    for _row in _csv.DictReader(_io.StringIO(text(_rel))):
        _uz_scan(_rel + " name_uz_lat", _row.get("name_uz_lat"))
for _m in re.finditer(r'\["([^"\\]*)", "[^"\\]*[Ѐ-ӿ]', app):
    _uz_scan("app.js uz array", _m.group(1))
_report_src = text("assets/report.js")
_s_block = _report_src[_report_src.index("const S = {"):]
_s_block = _s_block[:_s_block.index("};\nconst R")]
_s_lits = re.findall(r'"([^"\\]*)"', _s_block)
check(len(_s_lits) % 5 == 0 and len(_s_lits) >= 300,
      f"report strings five-language rows ({len(_s_lits)} strings)")
for _i in range(0, len(_s_lits), 5):
    _uz_scan("report.js uz", _s_lits[_i])
    check(all(_s_lits[_i:_i + 5]), "report string row complete in five languages")
check(not _uz_bad,
      "no old Uzbek Latin (Oʻ/Gʻ/Sh/Ch) outside documented exceptions"
      + (f" bad={_uz_bad[:5]}" if _uz_bad else ""))
_names = load("data/district_names.json")
_all_names = " ".join(r["name_uz_lat"]
                      for r in _names["regions"] + _names["districts"])
check(all(c in _all_names for c in "ÖöĞğŞşÇç"),
      "district/region names carry Ö/Ğ/Ş/Ç")
check("Özbekiston tumanlari" in text("README.md")
      and "ZRU-1184" in text("docs/ORTHOGRAPHY.md"),
      "README Uzbek subtitle new spelling + orthography doc")
for _fold in ['.replace(/ö/g, "o\'")', '.replace(/ğ/g, "g\'")',
              '.replace(/ş/g, "sh")', '.replace(/ç/g, "ch")']:
    check(_fold in app, f"search folds new letter: {_fold}")
check(app.index('.replace(/ş/g, "sh")') < app.index('.normalize("NFD")'),
      "search fold runs before NFD diacritic stripping")

# --- Analytical ecological report guard (v0.8.1) ---
# Ecological only: context population/area/temperature only, no
# socio-economic indicators/sections (Ochiq Tuman crosslink only);
# core argument first; PM2.5 annual ACAG vs current CAMS snapshot
# separate and dated, never spliced; five languages; print/PDF.
_report = text("assets/report.js")
check(os.path.isfile(os.path.join(ROOT, "docs/REPORT.md")),
      "docs/REPORT.md report documentation")
for _needle, _msg in [
        ('qs.get("report") === "analytical"', "deep link ?soato=&report=analytical"),
        ('assets/report.js?v=" + BUILD', "report module lazy-loaded cache-busted"),
        ('report=analytical&lang=${LANG}', "Report button on profile"),
        ('T("report_btn")', "Report button label five languages"),
        ('data-group="${f.properties.map_group}"', "choropleth exposes map group for outline")]:
    check(_needle in app, f"report: {_msg}")
check('["report_btn",' in lang_js, "report_btn language row")
_sec_block = _report[_report.index("const SECTIONS = ["):]
_sec_block = _sec_block[:_sec_block.index("];\nconst HAZARDS")]
_sec_ids = [x for x in re.findall(r'"([a-z0-9_]+)"', _sec_block)
            if x in by_id]
check(len(_sec_ids) >= 40, f"report curated indicators ({len(_sec_ids)})")
check(all(by_id[x].get("scope_class") in
          ("ecological", "allowed_context")
          for x in _sec_ids), "report indicators ecological/context only")
_ctx_ids = {i["id"] for i in inds if i.get("theme") == "context"}
_used_ctx = {x for x in re.findall(r'"([a-z0-9_]+)"', _report) if x in _ctx_ids}
check(_used_ctx <= {"population_context", "district_area_context",
                    "chelsa_temperature_january_1981_2010",
                    "chelsa_temperature_july_1981_2010"},
      f"report context only population/area/temperature ({sorted(_used_ctx)})")
for _banned in ["sewage", "drinking_water", "gas_share", "heating_share",
                "hot_water", "wage", "salary", "enterprise", "budget",
                "employment", "income_per", "grp_per", "composite_score"]:
    check(_banned not in _report, f"report scope: no socio-economic {_banned}")
_order = [_sec_block.index(f'"{x}"') for x in
          ["water", "land", "air", "hazards", "biodiversity", "climate"]]
check(_order == sorted(_order), "report section order water..climate")
check(_report.index('id="report-core"') < _report.index("for (const [id] of SECTIONS)"),
      "core argument bullets before detailed sections")
for _needle, _msg in [
        ("air-quality-api.open-meteo.com", "current CAMS snapshot fetched client-side"),
        ('id="pm-snapshot"', "snapshot in its own dated box"),
        ("never spliced", "PM2.5 separation stated"),
        ("birlaştirilmaydi", "PM2.5 separation stated in Uzbek Latin"),
        ("lineChart(pts, medPts", "annual chart carries annual series only"),
        ("window.print()", "client-side print/PDF"),
        ("text/csv", "evidence CSV download"),
        ("locatorHtml", "real locator in report"),
        ("drawReportMap", "real choropleths in report"),
        ("exposure_label", "hazards labelled exposure"),
        ("region_median_note", "region report median labelled with n"),
        ("kaa_names_note", "Karakalpak names fallback note in report"),
        ("tumanUrl", "Ochiq Tuman crosslink only")]:
    check(_needle in _report, f"report: {_msg}")
check(".report-selected{" in css and "@media print" in css
      and ".reportbtn{" in css, "report CSS outline + print + button")
check("analytical_report" in ver and "report=analytical" in ver["status"],
      "version.json analytical report status")


# --- Static district pages guard (v0.8.2) ---
check("build_static_districts" in text("scripts/stage_site.py"),
      "static pages generated in CI staging allowlist")
check(ver.get("static_district_pages", {}).get("pages") == 1030,
      "version.json static pages 1030")
with _tf.TemporaryDirectory() as _td:
    import build_static_districts as _bsd
    _n = _bsd.generate(_td)
    _pages = os.listdir(os.path.join(_td, "district"))
    check(_n == 1030 and len(_pages) == 1030,
          f"static district pages 206x5=1030 ({len(_pages)})")
    _sm = open(os.path.join(_td, "sitemap.xml"), encoding="utf-8").read()
    check(_sm.count("<url>") == 1035 and "district/nukus-city.html" in _sm
          and 'hreflang="kaa"' in _sm, "sitemap 1035 urls with hreflang")
    _uz = open(os.path.join(_td, "district", "kumkurgan-district.html"),
               encoding="utf-8").read()
    check("Qumqörğon" in _uz and "report=analytical" in _uz
          and 'hreflang="uz-Cyrl"' in _uz and "og:image" in _uz
          and "<svg" in _uz and "29,98" in _uz or "30,0" in _uz,
          "static uz page latest Latin, locator, report link, PM2.5")
    _kaa = open(os.path.join(_td, "district", "kumkurgan-district.kaa.html"),
                encoding="utf-8").read()
    check("0/206" in _kaa, "static kaa page names fallback note")
    check('class="locator-v5"' in _uz and 'class="loc-nation"' in _uz
          and 'class="loc-names"><h1>Qumqörğon' in _uz
          and 'class="loc-region"' in _uz and 'class="loc-district"' in _uz
          and "neighbour-label" in _uz
          and "grid-template-columns:1fr 1fr" not in _uz
          and _uz.index('loc-nation') < _uz.index('loc-names')
          < _uz.index('loc-region') < _uz.index('loc-district'),
          "static locator v5: small insets, name centred above district")
    check(not any(x in _uz for x in ["Oʻzbek", "Toshkent", "Chilonzor"]),
          "static uz page no old Uzbek Latin")
    # Neighbour interactivity on static pages (v0.8.3): neighbours
    # are same-language static links with headline tooltip data,
    # aria-labels and the progressive-enhancement script.
    check('class="loc-neighbour lf4" href=baysun-district.html' in _uz
          and 'data-label="Boysun tumani"' in _uz
          and 'data-tip="PM2.5 (2024):' in _uz
          and "Iyul örtaça harorati (1981–2010):" in _uz
          and "Aholi (kontekst) (2026):" in _uz
          and 'aria-label="Boysun tumani — PM2.5' in _uz
          and "<title>Boysun tumani — PM2.5" in _uz
          and 'assets/locator.js?v=1.0.0' in _uz
          and 'assets/style.css?v=1.0.0' in _uz
          and "#src-" not in _uz
          and "ACAG" not in _uz and "Manba:" not in _uz
          and "#sources" in _uz
          and "ACAG satellite PM2.5 population-weighted exposure, modelled; ecological" not in _uz
          and "Sentinel-2 vegetation fraction via Ochiq Mahalla stage" not in _uz,
          "static neighbour link + headline tooltip + aria + script")
    _ru = open(os.path.join(_td, "district", "kumkurgan-district.ru.html"),
               encoding="utf-8").read()
    check('href=baysun-district.ru.html' in _ru
          and "Средняя температура июля" in _ru,
          "static neighbour stays in same language (ru)")
    _all = set(_pages)
    _bad = []
    for _f in _pages:
        _h = open(os.path.join(_td, "district", _f),
                  encoding="utf-8").read()
        for _href in __import__("re").findall(
                r'class="(?:loc-neighbour|ln\d) [^"]*" href=([^ >]+)'
                r'|class="ln\d" href=([^ >]+)', _h):
            _href = _href[0] or _href[1]
            if _href not in _all:
                _bad.append((_f, _href))
    check(not _bad, f"static neighbour hrefs all resolve ({len(_bad)} bad)")


# --- Optimisation guard (v0.9.0) ---
# 15 series removed from the site (files retained in repo, never
# staged), slim runtime JSON identical to full downloads, data
# centre registry-only, plates parallel, static locator lean but
# complete (all links/titles/aria kept, insets carry no data-tip).
_REMOVED_OPT = [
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
    "built_volume_total_ghsl", "hydropower_operating_plant_count",
    "solid_waste_removed", "waste_to_recycling",
    "waste_collection_points"]
check(not (set(ids) & set(_REMOVED_OPT)),
      "v0.9.0 removed series not in site registry")
check(not ({"crop_all173_harvested_area_share_cropgrids",
       "crop_cotton_harvested_area_share_cropgrids",
       "crop_wheat_harvested_area_share_cropgrids"} & set(ids)),
      "cropland pressure context removed 2026-12-26")
for _rid in _REMOVED_OPT:
    _entry = _canon[_rid]
    check(_entry["status"] == "removed_optimisation"
          and _entry["series_file"] is None
          and "not staged/deployed" in _entry.get("scope_note", ""),
          f"{_rid} removed_optimisation with reason")
    check(os.path.isfile(os.path.join(
        ROOT, f"data/series/{_rid}.json")),
        f"{_rid} file retained in repo for provenance")
    check(_rid not in app and _rid not in _report,
          f"{_rid} not referenced by app/report")
_man_paths = {e["path"] for e in _man["files"]}
check(not any(any(r in mp for r in _REMOVED_OPT) for mp in _man_paths),
      "manifest carries no removed_optimisation series")
check({"data/climate_hazards_runtime.json",
       "data/aqueduct_runtime.json"} <= _man_paths,
      "manifest carries slim runtime files")
_hz_slim = load("data/climate_hazards_runtime.json")
check(all(_hz_slim["hazards"][h]["views"][v]["values"]
          == hz["hazards"][h]["views"][v]["values"]
          for h in hz["hazards"] for v in hz["hazards"][h]["views"]),
      "slim hazards values identical to full climate_hazards.json")
_aq_slim = load("data/aqueduct_runtime.json")
_aq_full = {r["map_group"]: r for r in aq["records"]}
check(len(_aq_slim["records"]) == 205 and all(
    all(r[k] == _aq_full[r["map_group"]][k] for k in
        ["bws_cat_dominant", "bws_score_valued_area_share_pct",
         "bws_raw_capped9999_area_share_pct"])
    for r in _aq_slim["records"]),
    "slim aqueduct values identical to full records (205 groups)")
check("data/climate_hazards_runtime.json" in _report
      and 'loadJSON("data/climate_hazards.json")' not in app,
      "plates/report fetch slim hazards, full file is download only")
check('"data/climate_hazards.json"' in app
      and '"data/aqueduct_district_water_stress.json"' in app,
      "full hazards/aqueduct JSON stay in data-centre downloads")
check('if (kind === "data")' in app
      and 'REGISTRY = await loadJSON("data/registry.json")' in app
      and app.index('if (kind === "data")') < app.index("await loadCore()"),
      "data centre loads registry only, no loadCore")
check("await Promise.all(chapters.map" in app
      and "extraPlates.flatMap" in app
      and "hzPromise" in app and "gwPromise" in app,
      "plates series fetches parallel (Promise.all, no lazy-load)")
check("svg.dataset.open" in _loc_js and "svg.dataset.tap" in _loc_js,
      "locator.js reads hoisted panel data-open/data-tap")
for _cls in [".lf0", ".lf1", ".lf2", ".lf3", ".lf4", ".lf5", ".ln0"]:
    check(_cls in css, f"static locator fill class {_cls} in CSS")
check("Douglas" in text("scripts/build_static_districts.py")
      and "_dp_closed" in text("scripts/build_static_districts.py"),
      "static paths Douglas-Peucker simplified")
with _tf.TemporaryDirectory() as _td:
    import build_static_districts as _bsd2
    _bsd2.generate(_td)
    _sizes = [os.path.getsize(os.path.join(_td, "district", f))
              for f in os.listdir(os.path.join(_td, "district"))]
    _mean = sum(_sizes) / len(_sizes)
    check(_mean < 75000,
          f"static district mean {_mean:,.0f} B (was 161,500 B)")
    _page = open(os.path.join(_td, "district",
                              "kumkurgan-district.html"),
                 encoding="utf-8").read()
    _links = _page.count('class="ln') + _page.count('class="loc-neighbour')
    check(_links >= 230 and _page.count("<title>") >= 230
          and _page.count("aria-label=") >= 230,
          f"static locator links/titles/aria kept ({_links} links)")
    check('style="fill' not in _page and "data-open=" in _page
          and _page.count("data-open=") == 1
          and _page.count("data-tap=") == 1,
          "static fill classes, data-open/data-tap hoisted once")
    _district_fig = _page[_page.index('class="loc-district"'):]
    check(_page.count("data-tip=")
          == _district_fig.count("data-tip="),
          "data-tip only on enlarged district panel, not insets")


# --- Pressure-scope removal guard (2026-12-26) ---
# Owner decision: remove ALL pressure/resource series, water
# withdrawal and Plate XII; plates I-XII (zones renumbered).
_REMOVED_SCOPE = [
    "built_up_share_ghsl", "air_pollutant_emissions",
    "built_volume_density_ghsl",
    "crop_all173_harvested_area_share_cropgrids",
    "crop_cotton_harvested_area_share_cropgrids",
    "crop_wheat_harvested_area_share_cropgrids",
    "landcover_built_share_esri", "landcover_crops_share_esri",
    "hydropower_operating_capacity_mw",
    "hydropower_planned_capacity_mw", "wind_speed_100m_mean",
    "solar_pv_potential", "solar_ghi_point",
    "wind_capacity_factor_iec3_100m", "wind_power_density_100m",
    "wind_yield_3mw_theoretical", "water_withdrawal_total",
    "water_withdrawal_by_sector",
    "cmip6_summer_wind_speed_historical_1995_2014_nex",
    "cmip6_summer_wind_speed_change_2041_2060_ssp245_nex",
    "cmip6_summer_wind_speed_change_2041_2060_ssp585_nex"]
check(len(_REMOVED_SCOPE) == 21
      and not (set(ids) & set(_REMOVED_SCOPE)),
      "pressure/withdrawal/Plate XII series not in site registry (21)")
check(all(_rid not in app and _rid not in _report
          and _rid not in lang_js
          and _rid not in text("data/registry.json")
          for _rid in _REMOVED_SCOPE),
      "no pressure ids in site registry/app/report/language")
check("pressure_label" not in _report and '"potential"' not in _report,
      "report has no pressure/potential section")
for _rid in _REMOVED_SCOPE:
    _entry = _canon[_rid]
    check(_entry["status"] == "removed_scope"
          and _entry["series_file"] is None
          and "not staged/deployed" in _entry.get("scope_note", ""),
          f"{_rid} removed_scope with reason")
    _retained = ("data/water_water_withdrawal_by_sector.json"
                 if _rid == "water_withdrawal_by_sector"
                 else f"data/series/{_rid}.json")
    check(os.path.isfile(os.path.join(ROOT, _retained)),
          f"{_rid} file retained in repo for provenance")
check(not any(any(r in mp for r in _REMOVED_SCOPE) for mp in _man_paths),
      "manifest carries no removed_scope series")
check("table05_built_up_area_region" not in _man_paths
      and not any("table05" in mp or "table07" in mp for mp in _man_paths),
      "manifest carries no built/withdrawal atlas tables")
_stage_src = text("scripts/stage_site.py")
check(all(_rid in _stage_src for _rid in _REMOVED_SCOPE)
      and "table05_built_up_area_region" in _stage_src
      and "table07_aral_withdrawal_limits_by_country" in _stage_src,
      "stage_site excludes pressure series + atlas tables")
check('"plate-13"' not in app and "plate_solar_wind" not in app
      and "XIII" not in text("plates.html")
      and "I–XII" in text("plates.html"),
      "plates I-XII, zones renumbered, no Plate XIII")
check(ver["indicators_on_site"] == 75
      and ver["indicators_in_district_profile"] == 42
      and ver["indicators_removed_scope"] == 26,
      "version.json counts 75/42, removed_scope 26")
check(all(x not in _env for x in _REMOVED_SCOPE),
      "environment.csv carries no pressure rows")



# --- Citations guard (v0.9.1) ---
# Owner: remove full citation/reference repetition every district/
# page, move full to About/Data. Figures show source_short + period
# linked to data.html#src-<id>; full source/licence/URLs render once
# in Data About/Sources; denominator/caveat notes stay visible in
# place; downloads retain full attribution (UNEP acknowledgement,
# OSM/HDX ODbL, CC BY/CC0 licence text preserved in full there).
for _m in inds:
    _c = _canon[_m["id"]]
    check(bool(_m.get("source_short"))
          and len(_m["source_short"]) <= 48
          and _m["source_short"] != _m["source"]
          and _c.get("source_short") == _m["source_short"],
          f"{_m['id']} source_short short + canonical mirror")
    check(_m.get("licence") == _c.get("licence")
          and (_m.get("source_urls") or []) == (_c.get("source_urls") or []),
          f"{_m['id']} licence/source_urls synced canonical -> site")
    if _m.get("note_key"):
        check(f'["{_m["note_key"]}",' in lang_js
              and _c.get("note_key") == _m["note_key"],
              f"{_m['id']} caveat note_key five languages + canonical")
    _sf = load(_m["series_file"])
    check(_sf.get("source_short") == _m["source_short"]
          and _sf.get("licence") == _m["licence"]
          and (_sf.get("source") == _m["source"]
               or _m["id"] == "aral_exposed_bed_area"),
          f"{_m['id']} series download retains full attribution")
for _key in ["sources", "about", "full_citations", "sources_intro",
             "about_intro", "cite_this", "licence_label",
             "unep_attribution_short", "boundaries_attribution",
             "imrs_attribution", "openmeteo_attribution",
             "downloads_attribution_note", "note_cams_point",
             "note_era5_point", "note_nex_coarse", "note_chelsa_baseline",
             "note_hansen_loss", "note_flood_risk_score"]:
    check(f'["{_key}",' in lang_js, f"citations language key {_key}")
check(app.count("esc(m.source)") == 1
      and 'id="about"' in app and 'id="sources"' in app
      and 'id="src-${id}"' in app
      and 'srcEntry("boundaries"' in app
      and 'srcEntry("unep"' in app
      and 'srcEntry("imrs-hse"' in app
      and 'srcEntry("open-meteo"' in app,
      "full source renders once: Data About/Sources anchored entries")
check("periodLine(m)" in app and "noteLine(m)" in app
      and "sourcesLink()" in app and "unep_attribution_short" in app
      and ".srclink{" in css and ".srcitem{" in css
      and "sourceLine" not in app and "sourceLine" not in _report
      and 'T("source"))}: ${esc(sourceShort' not in app,
      "period only beside figures, no per-indicator source names")
check("OE.periodLine(m)" in _report and "OE.noteLine(m)" in _report
      and "sourceFull" in _report
      and "r.sourceFull" in _report,
      "report short on page, full source in evidence CSV download")
_bsd = text("scripts/build_static_districts.py")
check("source_short" not in _bsd and "#src-" not in _bsd
      and "#sources" in _bsd
      and "caveat_" in _bsd and "?v=1.0.0" in _bsd,
      "static pages period + caveat, one Sources link, no source names")
_env_head = _env.splitlines()[0]
check(_env_head.endswith("source_short,source,licence"),
      "environment.csv attribution columns travel with rows")
_prov = load("data/atlas/provenance.json")
check("UNEP" in _prov["source"]["attribution_line"]
      and "non-commercial" in _prov["source"]["attribution_line"],
      "UNEP atlas download acknowledgement preserved in provenance")
check("ODbL" in text("data/boundaries.geojson")[:400],
      "boundary download ODbL attribution preserved")
check(os.path.isfile(os.path.join(ROOT, "CHANGELOG.md"))
      and "## 1.0.0" in text("CHANGELOG.md")
      and "CHANGELOG.md" in _stage_src,
      "CHANGELOG 1.0.0 present and staged")
check(full["version"] == "1.0.0"
      and "1.0.0" in text("CITATION.cff")
      and "version 1.0.0" in _lic
      and ver.get("citations_v094"),
      "canonical registry/CITATION/LICENSE-DATA at 1.0.0")

# --- Rankings guard (v0.9.3) ---
_rankable = [i for i in inds if i.get("rankable") is not False
             and "categorical" not in i["unit"]
             and i["spatial_support"] in ("district_aggregated_grid",
                 "district_measured", "feature_polygon")]
check(len(_rankable) == 40, f"rankings: 40 district-level numeric series ({len(_rankable)})")
check(ver.get("rankings", {}).get("indicators") == 40
      and "v0.9.2 rankings" in ver["status"],
      "version.json rankings status")
for needle, msg in [
        ("m.direction", "registry direction rules (v1.0)"),
        ("rankableIndicators", "rankable selector excludes context/point/basin"),
        ('m.rankable !== false', "registry rankable:false honoured"),
        ("best10", "best 10"), ("worst10", "worst 10"),
        ("highest10", "neutral highest 10"), ("lowest10", "neutral lowest 10"),
        ("full_ranking", "full sortable ranking"),
        ("rank-top", "map top highlight"), ("rank-bottom", "map bottom highlight"),
        ("rank-hover", "row hover map highlight"),
        ("national_rank_note", "region filter keeps national ranks"),
        ("ties_note", "ties + missing explained"),
        ('m.id === "population_context"', "Namangan population summed"),
        ("history.replaceState", "rankings deep link state")]:
    check(needle in app or needle in lang_js, f"rankings: {msg}")
for key in ["rankings", "rankings_intro", "best10", "worst10",
            "highest10", "lowest10", "ranked_count", "direction_neutral"]:
    check(f'"{key}"' in lang_js, f"rankings language key {key}")
check(".rank-cols{" in css and ".rank-top{" in css
      and "@media(max-width:700px)" in css,
      "rankings CSS desktop/mobile + map highlight")
check("rankings.html" in _stage_src and "rankings.html" in _bsd,
      "rankings staged + in generated sitemap")


# --- Benchmark A+B guard (v0.9.3) ---
for needle, msg in [
        ("chipsHtml", "state/trend/confidence/freshness chips"),
        ("stateChip", "percentile-fifth state, no invented grade"),
        ("trendChip", "trend only from comparable years"),
        ("trendStats", "trend statistics (v1.0)"),
        ("confidenceChip", "confidence by spatial support"),
        ("freshnessChip", "freshness badges"),
        ("howHtml", "why/how-to-read per series"),
        ("independent_note", "independent disclaimer"),
        ("compareAndCard", "compare tray + district card"),
        ("neighbourCodes", "neighbour median from shared boundary"),
        ("compare_neighbours", "neighbour median column"),
        ("district-card", "one-page printable card"),
        ("printing-card", "print only card"),
        ("tableTwinHtml", "table twin per map"),
        ("twinCsv", "CSV of exact map view"),
        ("landing-twin", "landing map twin"),
        ("plate-twin-", "plate map twins"),
        ("hz-twin-", "hazard map twins"),
        ("extra-twin-", "extra plate twins")]:
    check(needle in app or needle in lang_js, f"benchmark A+B: {msg}")
for key in ["independent_note","chip_state","chip_trend","chip_confidence",
            "chip_freshness","how_read","why_measure","compare_title",
            "card_btn","table_twin","download_csv"]:
    check(f'"{key}"' in lang_js, f"benchmark language key {key}")
check(".chips{" in css and ".twin{" in css and ".district-card{" in css
      and ".comparewrap" in css, "benchmark A+B CSS")
check(ver.get("benchmark_ab", {}).get("phase_a")
      and ver.get("benchmark_ab", {}).get("phase_b"),
      "version.json benchmark A+B record")


# ---- v1.0 programme guards ----
_reg = json.load(open(os.path.join(ROOT, "data/registry.json"), encoding="utf-8"))
_inds = _reg["indicators"]
check(len(_inds) == 75, "v1.0: 75 series")
check(all(i.get("direction") and i.get("quality_dimensions")
          and i.get("dataset_type") and "reporting_precision" in i
          for i in _inds), "v1.0: registry direction/quality/type/precision")
_pm = next(i for i in _inds if i["id"] == "pm25_exposure_population_weighted")
check(_pm["direction"] == "higher_worse", "v1.0: PM2.5 lower is better")
_bio = next(i for i in _inds if i["id"] == "biodiversity_intactness_msa")
check(_bio["direction"] == "higher_better", "v1.0: biodiversity higher better")
_w = json.load(open(os.path.join(
    ROOT, "data/water_surface_water_permanent_share.json"), encoding="utf-8"))
_wv = [v[0] for v in _w["values"].values()]
check(len(_wv) == 205 and sum(x == 0 for x in _wv) == 7
      and sum(0 < x < 0.05 for x in _wv) == 46,
      "v1.0: permanent water 205/7 zero/46 tiny positive")
for needle, msg in [("fmtNum", "adaptive formatter"),
                    ("fmtNum", "below-precision less-than notation"),
                    ("theilSen", "Theil-Sen"), ("mannKendall", "Mann-Kendall"),
                    ("inequalityStats", "inequality module"),
                    ("moransI", "spatial Moran"), ("renderHotspots", "hotspots"),
                    ("data_status_title", "data status"),
                    ("map-play", "map animation"), ("class_fixed", "fixed breaks")]:
    check(needle in app or needle in lang_js, f"v1.0: {msg}")
check(os.path.exists(os.path.join(ROOT, "analysis.html")), "v1.0: analysis page")
check(os.path.exists(os.path.join(ROOT, "PROJECT_PROGRESS.md")),
      "v1.0: PROJECT_PROGRESS.md")


print(f"\n{'ALL OK' if not FAIL else str(len(FAIL)) + ' FAILURES'}")
sys.exit(1 if FAIL else 0)
