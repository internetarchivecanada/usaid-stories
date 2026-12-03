#!/usr/bin/env python3
"""Read the original site's map data file and write data/places.json.

The interactive map at stories.usaid.gov/usaidmap/ read its pins from a data file. The Wayback Machine saved that
file on April 7, 2020 (raw/pages-extra/uploads-usaidmap.json). Its "results" entries are one-sentence results, each
tied to a place by its identifier (for example what-usaid-is-doing-in-haiti-1). This keeps each sentence as USAID
wrote it and groups the sentences by that place.

    python3 tools/places.py
"""
import html
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CAPTURE = "20200407213630"
NAMES = {
    "the-westbank": "West Bank and Gaza", "senegal-3": "Senegal", "drc": "Democratic Republic of the Congo", "cote-divoire": "Côte d’Ivoire",
    "the-philippines": "Philippines", "north-sudan": "Sudan", "el-salvador": "El Salvador",
    "burkina-faso": "Burkina Faso", "sierra-leone": "Sierra Leone", "sri-lanka": "Sri Lanka",
    "south-africa": "South Africa", "south-sudan": "South Sudan", "hermines-hopes": "Haiti",
}


def main():
    d = json.load(open(os.path.join(ROOT, "raw/pages-extra/uploads-usaidmap.json"), encoding="utf-8"))
    locations = d["levels"][0]["locations"]
    places = []
    for x in locations:
        if x.get("category") != "results":
            continue
        slug = re.sub(r"^(what-usaid-is-doing-in-|what-is-usaid-doing-in-|usaid-)", "", x["id"])
        slug = re.sub(r"-\d+$", "", slug)
        m = re.search(r"<p>(.*?)</p>", x["description"], flags=re.S)
        text = html.unescape(re.sub(r"<[^>]+>", "", m.group(1))).strip() if m else ""
        if not text:
            continue
        places.append({"place": NAMES.get(slug, slug.replace("-", " ").title()), "id": x["id"], "text": re.sub(r"\s+", " ", text)})
    places.sort(key=lambda p: (p["place"], p["id"]))
    out = {"capture": CAPTURE, "original": "https://stories.usaid.gov/wp-content/uploads/usaidmap/usaidmap.json",
           "story_pins": sum(1 for x in locations if x.get("category") == "stories"), "places": places}
    json.dump(out, open(os.path.join(ROOT, "data/places.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(len(places), "result sentences for", len({p["place"] for p in places}), "places;", out["story_pins"], "story pins")
    for p in places:
        if p["id"].startswith(("usaid-", "what-usaid-is-doing-in-north", "what-usaid-is-doing-in-hermines", "what-usaid-is-doing-in-the-")) or "senegal" in p["id"]:
            print("  check:", p["place"], "|", p["id"], "|", p["text"][:110])


if __name__ == "__main__":
    main()
