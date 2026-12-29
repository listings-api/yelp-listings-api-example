#!/bin/bash
# Creates one location per branch file, one request at a time, and stops at the first problem.
# Needs a Listings API key with Write access in LISTINGSAPI_KEY.
# Run the store-code lookup first (bash requests.sh codes) and set aside any branch that already exists.
set -eu
API="https://listingsapi.com/api/v4"
: "${LISTINGSAPI_KEY:?Set LISTINGSAPI_KEY first}"
# Every file is checked before the first request. Sample data never leaves this folder.
if ! python3 check.py --for-submit; then
  exit 1
fi
for file in branch-*.json; do
  curl -fsS -X POST "$API/locations" \
    -H "Authorization: API $LISTINGSAPI_KEY" \
    -H "Content-Type: application/json" \
    --data-binary "@$file" -o "result-$file"
  python3 verify.py "$file" "result-$file" || exit 1
done
