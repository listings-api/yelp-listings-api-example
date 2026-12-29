#!/bin/bash
# The read requests from the video. A key with Read access is enough.
# Usage: bash requests.sh sites|codes|status|sources|reviews
set -eu
API="https://listingsapi.com/api/v4"
: "${LISTINGSAPI_KEY:?Set LISTINGSAPI_KEY first}"
AUTH="Authorization: API $LISTINGSAPI_KEY"
KIND="${1:-}"
case "$KIND" in
  sites)   curl -fsS "$API/plan-sites" -H "$AUTH" -o sites.json ;;
  codes)   # The store codes from the branch files in this folder, or the ones you pass: bash requests.sh codes PET-02
           shift; codes=$(python3 -c 'import json,sys,glob; c=sys.argv[1:] or [json.load(open(f))["input"]["storeId"] for f in sorted(glob.glob("branch-*.json"))]; print(json.dumps(c))' "$@")
           curl -fsSG "$API/locations-by-store-codes" -H "$AUTH" --data-urlencode "storeCodes=$codes" -o codes.json ;;
  status)  curl -fsS "$API/locations/$LOCATION_ID/listings/premium" -H "$AUTH" -o status.json ;;
  sources) curl -fsS "$API/reviews/site-config" -H "$AUTH" -o sources.json ;;
  reviews) curl -fsSG "$API/locations/$LOCATION_ID/reviews" -H "$AUTH" \
             --data-urlencode 'siteUrls=["yelp.com"]' --data-urlencode 'first=10' -o reviews.json ;;
  *) echo "Usage: bash requests.sh sites|codes|status|sources|reviews"; exit 1 ;;
esac
python3 view.py "$KIND"
