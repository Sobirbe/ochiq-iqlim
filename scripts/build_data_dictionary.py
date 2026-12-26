#!/usr/bin/env python3
"""Generate data/data_dictionary.json + data/geography_crosswalk.json
from the registry and district names. Raw precision preserved in
series files; stable indicator ids; licence carve-outs retained."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
reg = json.load(open(f"{ROOT}/data/registry.json", encoding="utf-8"))
names = json.load(open(f"{ROOT}/data/district_names.json", encoding="utf-8"))
dd = {"generated_from": "data/registry.json",
      "fields": ["indicator_id", "theme", "unit", "spatial_support",
                 "temporal_support", "source", "source_urls", "licence",
                 "direction", "reporting_precision", "evidence_quality",
                 "dataset_type", "series_file"],
      "indicators": [{k: i.get(k) for k in
                      ["id", "theme", "unit", "spatial_support",
                       "temporal_support", "source", "source_urls",
                       "licence", "direction", "reporting_precision",
                       "evidence_quality", "dataset_type", "series_file",
                       "labels"]} for i in reg["indicators"]]}
json.dump(dd, open(f"{ROOT}/data/data_dictionary.json", "w",
                   encoding="utf-8"), ensure_ascii=False, indent=1)
geo = json.load(open(f"{ROOT}/data/boundaries.geojson", encoding="utf-8"))
group_of = {}
for f in geo["features"]:
    for code in f["properties"]["map_group"].split("+"):
        group_of[code] = f["properties"]["map_group"]
cross = {"note": "206 administrative units, 205 mapped groups; Namangan "
                 "city+district combined, never disaggregated. Candidate "
                 "OSM/HDX geometry, not official boundaries.",
         "districts": [{**d, "map_group": group_of.get(d["soato_code"])}
                       for d in names["districts"]],
         "regions": names["regions"]}
json.dump(cross, open(f"{ROOT}/data/geography_crosswalk.json", "w",
                      encoding="utf-8"), ensure_ascii=False, indent=1)
print("dictionary", len(dd["indicators"]), "crosswalk", len(cross["districts"]))
