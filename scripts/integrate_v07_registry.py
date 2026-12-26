#!/usr/bin/env python3
"""Integrate v0.7.0 series into canonical + site registries.

Idempotent: re-running replaces the v0.7.0 entries. Series files are
built by scripts/build_imrs_plates_v07.py. Counts: site 95 -> 111,
canonical published 83 -> 99, candidate_later 16 -> 13 (solar +
2 Koeppen classes promoted), total registered 118 -> 131.
"""
import json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LANGS = ["uz-Latn", "uz-Cyrl", "kaa", "ru", "en"]

CHELSA_SRC = ("CHELSA V2.1 climatologies 1981–2010 (Karger et al., "
              "EnviDat doi:10.16904/envidat.228), 30 arc-second grid, "
              "district-area mean; modelled/downscaled, not a station "
              "observation. Baseline differs from the ERA5 1991–2020 "
              "annual normals on this site.")
GSA_SRC = ("Global Solar Atlas 2.2 (World Bank Group ESMAP / Solargis), "
           "long-term average to 2025 at district representative point; "
           "modelled point value, not a district-area mean. Country GIS "
           "bundle URLs returned 404 (checked 2026-12-25), so point "
           "values from the atlas data API are published instead.")
GWA_SRC = ("Global Wind Atlas 4.0 (DTU Wind / World Bank Group ESMAP, "
           "data by Vortex) — UZB country GeoTIFF, district-area mean; "
           "modelled climatology, screening only.")
NEX_WIND_SRC = ("NASA NEX-GDDP-CMIP6 ensemble-median monthly sfcWind "
                "(0.25°), May–September mean area-weighted to district; "
                "modelled projection context, coarse grid shared by "
                "neighbours — do not rank districts. Mean wind, not "
                "strong-wind day count.")

# id, theme, also_in, unit, support, source, licence, labels(5), def_en
NEW = [
 ("chelsa_temperature_january_1981_2010", "context", ["land", "hazards"],
  "°C", "district_aggregated_grid", CHELSA_SRC, "CC0 1.0 (CHELSA V2.1, EnviDat).",
  ["Yanvar örtaça harorati 1981–2010 (CHELSA)",
   "Январ ўртача ҳарорати 1981–2010 (CHELSA)",
   "Yanvar ortasha temperaturası 1981–2010 (CHELSA)",
   "Средняя температура января 1981–2010 (CHELSA)",
   "Mean January temperature 1981–2010 (CHELSA)"],
  "District-area mean January air temperature, CHELSA V2.1 1981–2010 climatology (context)."),
 ("chelsa_temperature_july_1981_2010", "context", ["land", "hazards"],
  "°C", "district_aggregated_grid", CHELSA_SRC, "CC0 1.0 (CHELSA V2.1, EnviDat).",
  ["Iyul örtaça harorati 1981–2010 (CHELSA)",
   "Июл ўртача ҳарорати 1981–2010 (CHELSA)",
   "Iyul ortasha temperaturası 1981–2010 (CHELSA)",
   "Средняя температура июля 1981–2010 (CHELSA)",
   "Mean July temperature 1981–2010 (CHELSA)"],
  "District-area mean July air temperature, CHELSA V2.1 1981–2010 climatology (context)."),
 ("chelsa_precipitation_january_1981_2010", "water", ["land"],
  "mm/month", "district_aggregated_grid", CHELSA_SRC, "CC0 1.0 (CHELSA V2.1, EnviDat).",
  ["Yanvar yoğini 1981–2010 (CHELSA)",
   "Январ ёғини 1981–2010 (CHELSA)",
   "Yanvar jawını 1981–2010 (CHELSA)",
   "Осадки января 1981–2010 (CHELSA)",
   "January precipitation 1981–2010 (CHELSA)"],
  "District-area mean January precipitation total, CHELSA V2.1 1981–2010 climatology."),
 ("chelsa_precipitation_july_1981_2010", "water", ["land"],
  "mm/month", "district_aggregated_grid", CHELSA_SRC, "CC0 1.0 (CHELSA V2.1, EnviDat).",
  ["Iyul yoğini 1981–2010 (CHELSA)",
   "Июл ёғини 1981–2010 (CHELSA)",
   "Iyul jawını 1981–2010 (CHELSA)",
   "Осадки июля 1981–2010 (CHELSA)",
   "July precipitation 1981–2010 (CHELSA)"],
  "District-area mean July precipitation total, CHELSA V2.1 1981–2010 climatology."),
 ("solar_pv_potential", "land", None,
  "kWh/kWp/year", "point_station", GSA_SRC,
  "CC BY 4.0 (Global Solar Atlas data products; World Bank dataset 0040270). Attribution: World Bank Group / ESMAP / Solargis.",
  ["Fotoelektr salohiyati (PVOUT, nuqta)",
   "Фотоэлектрик салоҳияти (PVOUT, нуқта)",
   "Fotoelektr potencialı (PVOUT, noqat)",
   "Фотоэлектрический потенциал (PVOUT, точка)",
   "Photovoltaic power potential (PVOUT, point)"],
  "Long-term average PV yield per kWp at the district representative point (Global Solar Atlas PVOUT_csi). Resource context, not a site assessment; no exclusion zones applied, unlike the IMRS/HSE atlas map."),
 ("solar_ghi_point", "land", None,
  "kWh/m²/year", "point_station", GSA_SRC,
  "CC BY 4.0 (Global Solar Atlas data products). Attribution: World Bank Group / ESMAP / Solargis.",
  ["Global gorizontal nurlaniş (GHI, nuqta)",
   "Глобал горизонтал нурланиш (GHI, нуқта)",
   "Global gorizontal nurlanıw (GHI, noqat)",
   "Глобальная горизонтальная радиация (GHI, точка)",
   "Global horizontal irradiation (GHI, point)"],
  "Long-term average global horizontal irradiation at the district representative point (Global Solar Atlas)."),
 ("wind_capacity_factor_iec3_100m", "land", None,
  "%", "district_aggregated_grid", GWA_SRC,
  "CC BY 4.0 (GWA Terms of Use, amended 2025-05-01). Attribution: Global Wind Atlas 4.0, DTU / World Bank Group ESMAP, data by Vortex.",
  ["Şamol quvvat koeffitsienti IEC3, 100 m",
   "Шамол қувват коэффициенти IEC3, 100 м",
   "Samal quwat koefficienti IEC3, 100 m",
   "Коэффициент использования мощности IEC3, 100 м",
   "Wind capacity factor IEC3 at 100 m"],
  "District-area mean gross capacity factor for an IEC class III reference turbine at 100 m (Global Wind Atlas 4.0). Screening climatology, not measured output."),
 ("wind_power_density_100m", "land", None,
  "W/m²", "district_aggregated_grid", GWA_SRC,
  "CC BY 4.0 (GWA Terms of Use, amended 2025-05-01). Attribution: Global Wind Atlas 4.0, DTU / World Bank Group ESMAP, data by Vortex.",
  ["Şamol quvvat ziçligi, 100 m",
   "Шамол қувват зичлиги, 100 м",
   "Samal quwat tıǵızlıǵı, 100 m",
   "Плотность мощности ветра на 100 м",
   "Wind power density at 100 m"],
  "District-area mean wind power density at 100 m (Global Wind Atlas 4.0)."),
 ("wind_yield_3mw_theoretical", "land", None,
  "MWh/year", "district_aggregated_grid",
  GWA_SRC + " Yield derived here: district-mean IEC3 capacity factor × 3 MW × 8760 h.",
  "CC BY 4.0 (GWA Terms of Use, amended 2025-05-01). Attribution: Global Wind Atlas 4.0, DTU / World Bank Group ESMAP, data by Vortex.",
  ["3 MVt turbina nazariy işlab çiqarişi",
   "3 МВт турбина назарий ишлаб чиқариши",
   "3 MVt turbina teoriyalıq islep shıǵarıwı",
   "Теоретическая выработка турбины 3 МВт",
   "Theoretical yield of a 3 MW turbine"],
  "Derived theoretical annual yield of a 3 MW IEC3 turbine at the district-mean capacity factor. District means hide the best sites and include unsuitable land; screening only, never a project yield."),
 ("cmip6_summer_wind_speed_historical_1995_2014_nex", "hazards", ["land"],
  "m/s", "district_aggregated_grid", NEX_WIND_SRC,
  "CC0 (NEX-GDDP-CMIP6 outputs).",
  ["Yozgi örtaça şamol 1995–2014 (CMIP6)",
   "Ёзги ўртача шамол 1995–2014 (CMIP6)",
   "Jazǵı ortasha samal 1995–2014 (CMIP6)",
   "Средний летний ветер 1995–2014 (CMIP6)",
   "Summer mean wind speed 1995–2014 (CMIP6)"],
  "May–September mean near-surface wind speed, NEX-GDDP-CMIP6 ensemble median 1995–2014, coarse grid area-weighted to district."),
 ("cmip6_summer_wind_speed_change_2041_2060_ssp245_nex", "hazards", ["land"],
  "m/s", "district_aggregated_grid", NEX_WIND_SRC,
  "CC0 (NEX-GDDP-CMIP6 outputs).",
  ["Yozgi şamol özgarişi 2041–2060, SSP2-4.5",
   "Ёзги шамол ўзгариши 2041–2060, SSP2-4.5",
   "Jazǵı samal ózgerisi 2041–2060, SSP2-4.5",
   "Изменение летнего ветра 2041–2060, SSP2-4.5",
   "Summer wind speed change 2041–2060, SSP2-4.5"],
  "Change in May–September mean wind speed, 2041–2060 SSP2-4.5 minus 1995–2014 (NEX-GDDP-CMIP6 ensemble median). Mean wind change, not the IMRS/HSE strong-wind day count."),
 ("cmip6_summer_wind_speed_change_2041_2060_ssp585_nex", "hazards", ["land"],
  "m/s", "district_aggregated_grid", NEX_WIND_SRC,
  "CC0 (NEX-GDDP-CMIP6 outputs).",
  ["Yozgi şamol özgarişi 2041–2060, SSP5-8.5",
   "Ёзги шамол ўзгариши 2041–2060, SSP5-8.5",
   "Jazǵı samal ózgerisi 2041–2060, SSP5-8.5",
   "Изменение летнего ветра 2041–2060, SSP5-8.5",
   "Summer wind speed change 2041–2060, SSP5-8.5"],
  "Change in May–September mean wind speed, 2041–2060 SSP5-8.5 minus 1995–2014 (NEX-GDDP-CMIP6 ensemble median). Mean wind change, not the IMRS/HSE strong-wind day count."),
 ("groundwater_storage_anomaly_g3p", "water", None,
  "mm", "national_context",
  "Güntner et al. (2024) Global Gravity-based Groundwater Product (G3P) V.1.12, GFZ Data Services, doi:10.5880/G3P.2024.001; Uzbekistan-territory mean of the 0.5° / 250 km-filtered grid. Basin/national context only — no district values.",
  "CC BY 4.0 (GFZ Data Services).",
  ["Yer osti suvi zaxirasi anomaliyasi (G3P, mamlakat)",
   "Ер ости суви захираси аномалияси (G3P, мамлакат)",
   "Jer astı suwı qorı anomaliyası (G3P, mámleket)",
   "Аномалия запасов подземных вод (G3P, страна)",
   "Groundwater storage anomaly (G3P, national)"],
  "Annual mean groundwater storage anomaly (mm equivalent water height), Uzbekistan-territory mean of the G3P GRACE-derived grid. Effective resolution ~250 km: national/basin context only, never a district value. District groundwater level and salinity remain a documented gap."),
 ("koppen_geiger_dominant_class_1991_2020", "land", None,
  "Köppen-Geiger class (categorical)", "district_aggregated_grid",
  "Beck et al. (2023) High-resolution (1 km) Köppen-Geiger maps, figshare 21789074 v2; dominant class = modal 1 km class by district area (205 groups). Context label only.",
  "CC BY 4.0 (Beck et al. 2023).",
  ["Köppen-Geiger iqlim sinfi 1991–2020 (ustun)",
   "Köppen-Geiger иқлим синфи 1991–2020 (устун)",
   "Köppen-Geiger klimat klassı 1991–2020 (ústem)",
   "Класс климата Кёппена-Гейгера 1991–2020 (доминирующий)",
   "Köppen-Geiger climate class 1991–2020 (dominant)"],
  "Dominant (modal by area) Köppen-Geiger class 1991–2020. Class names in five languages on Plate XII; Karakalpak class names are drafts pending native review."),
 ("koppen_geiger_dominant_class_2041_2070_ssp245", "land", ["hazards"],
  "Köppen-Geiger class (categorical)", "district_aggregated_grid",
  "Beck et al. (2023) High-resolution (1 km) Köppen-Geiger maps, figshare 21789074 v2; dominant class = modal 1 km class by district area (205 groups), CMIP6-constrained projection. Context label only.",
  "CC BY 4.0 (Beck et al. 2023).",
  ["Köppen-Geiger sinfi 2041–2070 SSP2-4.5 (ustun, prognoz)",
   "Köppen-Geiger синфи 2041–2070 SSP2-4.5 (устун, прогноз)",
   "Köppen-Geiger klassı 2041–2070 SSP2-4.5 (ústem, boljaw)",
   "Класс Кёппена-Гейгера 2041–2070 SSP2-4.5 (доминирующий, проекция)",
   "Köppen-Geiger class 2041–2070 SSP2-4.5 (dominant, projected)"],
  "Projected dominant Köppen-Geiger class 2041–2070 under SSP2-4.5 (Beck et al. 2023). Projection, not observation."),
 ("ecoregion_dominant_name", "biodiversity", ["land"],
  "ecoregion (categorical)", "district_aggregated_grid",
  "RESOLVE Ecoregions 2017 (Dinerstein et al. 2017); dominant ecoregion by district area. English source names; Uzbek/Russian renderings on Plate XII, Karakalpak falls back to Uzbek Latin pending native review.",
  "CC BY 4.0 (RESOLVE Ecoregions 2017).",
  ["Ustun ekoregion (nomi)",
   "Устун экорегион (номи)",
   "Ústem ekoregion (atı)",
   "Доминирующий экорегион (название)",
   "Dominant ecoregion (name)"],
  "Name of the dominant RESOLVE ecoregion by district area (2017 static map). Muynak district is only 48% covered by terrestrial ecoregions in the source (rest Aral water); read with the dominant-share series."),
]

DEF_TPL = {
 "uz-Latn": "{label}. Birlik: {unit}. Manba va usul: {source}",
 "uz-Cyrl": "{label}. Бирлик: {unit}. Манба ва усул: {source}",
 "kaa": "{label}. Birlik: {unit}. Derek hám usıl: {source}",
 "ru": "{label}. Единица: {unit}. Источник и метод: {source}",
}

def load(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return json.load(f)

def save(rel, obj):
    with open(os.path.join(ROOT, rel), "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)
        f.write("\n")

full = load("data/indicator_registry.json")
site = load("data/registry.json")
new_ids = [n[0] for n in NEW]
full["indicators"] = [i for i in full["indicators"]
                      if i["indicator_id"] not in new_ids]
site["indicators"] = [i for i in site["indicators"] if i["id"] not in new_ids]

for sid, theme, also, unit, support, source, licence, labels, def_en in NEW:
    series = load(f"data/series/{sid}.json")
    labels_d = dict(zip(LANGS, labels))
    definition = {lang: DEF_TPL[lang].format(
        label=labels_d[lang], unit=unit, source=source)
        for lang in LANGS if lang != "en"}
    definition["en"] = def_en
    n = len(series["values"])
    full["indicators"].append({
        "indicator_id": sid, "subtheme": theme, "status": "published",
        "phase": None, "tier": "context", "spatial_support": support,
        "unit": unit, "polarity": "context", "quality_flag": "modelled",
        "source": source, "source_urls": [],
        "calculation": series.get("period", ""),
        "licence": licence,
        "coverage": {"district_groups_with_data": n,
                     "district_groups_total": 205 if n > 1 else 1,
                     "observations": n,
                     "period": series.get("period", "")},
        "update_frequency": "on source release",
        "update_path": "scripts/build_imrs_plates_v07.py",
        "series_file": f"data/series/{sid}.json",
        "labels": labels_d, "definition": definition,
    })
    entry = {"id": sid, "theme": theme, "unit": unit,
             "spatial_support": support, "source": source,
             "labels": labels_d,
             "series_file": f"data/series/{sid}.json",
             "period": series.get("period", ""),
             "polarity": "context", "show_in_profile": True}
    if also:
        entry["also_in"] = also
    site["indicators"].append(entry)

from collections import Counter
counts = Counter(i["status"] for i in full["indicators"])
full["counts"] = {"carry_over": counts["carry_over"],
                  "published": counts["published"],
                  "candidate_phase_1": counts.get("candidate_phase_1", 0),
                  "candidate_later": counts["candidate_later"],
                  "gap": counts["gap"],
                  "removed_scope": counts.get("removed_scope", 0),
                  "total_registered": len(full["indicators"])}
full["version"] = "0.7.0"
# landing map options: add the new headline maps
opts = site.setdefault("map_options", {})
for theme, sid in [("water", "chelsa_precipitation_january_1981_2010"),
                   ("land", "solar_pv_potential"),
                   ("land", "wind_yield_3mw_theoretical"),
                   ("land", "chelsa_temperature_july_1981_2010"),
                   ("hazards", "cmip6_summer_wind_speed_change_2041_2060_ssp585_nex"),
                   ("biodiversity", "ecoregion_dominant_share")]:
    if sid not in opts.get(theme, []):
        opts.setdefault(theme, []).append(sid)
save("data/indicator_registry.json", full)
save("data/registry.json", site)
print("site indicators", len(site["indicators"]), "counts", full["counts"])
