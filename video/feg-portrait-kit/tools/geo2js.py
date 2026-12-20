#!/usr/bin/env python3
"""Convertit geo/*.json (données cartographiques, voir geo/SOURCES.md) en assets/geo/*.js
chargés par build.mjs : window.GEO_GA (Gabon) et window.GEO_LBV (Libreville)."""
import json, os
here = os.path.dirname(os.path.abspath(__file__))
kit = os.path.dirname(here)
out = os.path.join(kit, "assets", "geo")
os.makedirs(out, exist_ok=True)

def dump(name, var, d, keep):
    o = {k: d[k] for k in keep if k in d}
    o["credit"] = d["meta"]["credit"]
    s = "window.%s = %s;\n" % (var, json.dumps(o, ensure_ascii=False, separators=(",", ":")))
    open(os.path.join(out, name), "w", encoding="utf8").write(s)
    print(name, len(s))

ga = json.load(open(os.path.join(kit, "geo", "gabon.json"), encoding="utf8"))
dump("gabon.js", "GEO_GA", ga, ["proj", "gabon", "neighbors", "borders", "rivers", "komo_estuary", "lakes", "cities"])
lb = json.load(open(os.path.join(kit, "geo", "libreville.json"), encoding="utf8"))
dump("libreville.js", "GEO_LBV", lb, ["proj", "land", "roads", "seafront", "airport", "places"])
