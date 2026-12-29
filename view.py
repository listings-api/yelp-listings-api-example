"""Pulls the Yelp parts out of each saved response. Usage: python3 view.py sites|codes|status|sources|reviews"""
import json, sys

kind = sys.argv[1]
FIELD = {"sites": "planSites", "codes": "getLocationsByStoreCodes", "status": "listingsForLocation",
         "sources": "interactionSiteConfig", "reviews": "interactions"}[kind]
body = json.load(open(f"{kind}.json"))
# An error or a missing field is not an empty result: stop instead of printing zeros.
if not isinstance(body, dict) or body.get("error") or body.get("errors"):
    sys.exit(f"The {kind} request returned an error: {json.dumps(body)[:300]}")
data = body.get("data")
if not isinstance(data, dict) or FIELD not in data:
    sys.exit(f"The {kind} response has no {FIELD} field. Check the request.")
if data[FIELD] is None and kind != "codes":
    sys.exit(f"The {kind} response returned {FIELD}: null. Check the location ID and plan.")
if kind in ("sites", "status", "sources") and not isinstance(data[FIELD], list):
    sys.exit(f"The {kind} response's {FIELD} is not a list. Check the request.")
if kind == "reviews" and not isinstance(data[FIELD], dict):
    sys.exit("The reviews response's interactions is not an object. Check the request.")

if kind == "sites":
    yelp = next((s for s in data.get("planSites") or [] if s.get("name") == "Yelp"), None)
    if not yelp:
        sys.exit("Yelp is not on this plan.")
    print(json.dumps({k: yelp.get(k) for k in ("name", "id", "url")}, indent=2))
    print("US supported:", "US" in (yelp.get("supportedCountries") or []))
elif kind == "codes":
    found = data.get("getLocationsByStoreCodes")  # null when nothing matches
    if found is not None and not isinstance(found, list):
        sys.exit("The codes response is not a list or null. Check the request.")
    print("Matching store codes:", len(found or []))
    for loc in found or []:
        print(loc.get("storeId"), loc.get("id"))
elif kind == "status":
    rows = data.get("listingsForLocation") or []
    yelp = [r for r in rows if (r.get("site") or {}).get("name") == "Yelp"]
    print("Premium listing rows:", len(rows))
    print("Rows for Yelp:", len(yelp))
    for r in yelp:
        print(r.get("syncStatus"), r.get("listingUrl") or "", r.get("syncIssue") or "")
elif kind == "sources":
    for s in data.get("interactionSiteConfig") or []:
        if s.get("site") == "Yelp":
            print(json.dumps({"siteUrl": s.get("siteUrl")}, indent=2))
elif kind == "reviews":
    edges = data["interactions"].get("edges")
    if not isinstance(edges, list):
        sys.exit("The reviews response has no list of edges. Check the request.")
    print("Reviews on this page:", len(edges))
