# Yelp listings API example: 3 stores with the same name

Yelp listings API example code from the Listings API video "Yelp listings API workflow for 3 stores with the same name". It keeps same-name branches apart by store code. Run the store-code lookup on its own before creating any locations. The sample batch stops locally; with real, checked files, `submit.sh` makes 1 create request per file, set to Yelp only. Then read the Yelp listing status and Yelp reviews for one location.

The scripts follow the code in the video, with stricter checks added so they are safe to copy.

Listings API is a third-party service, not Yelp's own API.

- **Video:** https://www.youtube.com/watch?v=PENDING_YOUTUBE_ID
- **Write-up:** https://www.listingsapi.com/blog/yelp-listings-api
- **API reference:** [List plan sites](https://listingsapi.com/docs/api/plan-sites-list) · [Locations by store codes](https://listingsapi.com/docs/api/locations-by-store-codes) · [Create a location](https://listingsapi.com/docs/api/locations-create) · [Premium listings](https://listingsapi.com/docs/api/listings-premium-list) · [List reviews](https://listingsapi.com/docs/api/interactions-list)

## What's here

| File | What it does |
|---|---|
| `branch-1.json` … `branch-3.json` | 3 sample stores (Cedar Pets Demo), each with its own store code and `enabledSiteIds: [2]` (Yelp only). All sample data |
| `check.py` | Local checks on every file: required fields present, missing or repeated store code, `enabledSiteIds: [2]`, US, phone format, 200-character description. `--for-submit` also refuses sample data. Sends nothing |
| `branches.py` | Prints store code, phone and street for each file |
| `submit.sh` | Checks every file first (`check.py --for-submit`), then sends 1 create request per file. Sends nothing while any file is invalid or still holds sample data |
| `verify.py` | Checks each create response: `success` is true, an ID came back, the store code matches. Stops the batch otherwise |
| `requests.sh` | The read requests from the video: `sites`, `codes` (the codes in your branch files, or the ones you pass), `status`, `sources`, `reviews` |
| `view.py` | Pulls the Yelp parts out of each saved response. Stops on an error or a missing field instead of printing zeros |
| `inbox.py` | Design example: unanswered 1- and 2-star reviews grouped by store code |
| `update-phone.json` | The phone update body for one location (shown in the video, not sent) |

## Setup

1. Python 3.9 or later and curl. No packages to install.
2. `cp .env.example .env`, add your key and a location ID, then `set -a; . ./.env; set +a`.
3. Run `python3 check.py`, then `bash requests.sh sites` and `bash requests.sh codes`.
4. With a location of your own: `bash requests.sh status`, `bash requests.sh sources` and `bash requests.sh reviews`.

A Read key is enough for the lookups. `submit.sh` creates locations, so it needs a Write key, and it refuses to run until you replace the sample stores with real ones.

Before you run `submit.sh`, compare each store's address and phone number with your existing locations, and move any branch that already exists out of the folder. Update that location by its ID instead.

## Read the results correctly

- **Yelp is site ID 2** for submissions. For reviews, filter by the domain `yelp.com`.
- **Leave out `enabledSiteIds`** and the location is created for every site on your plan.
- **A store code lookup with no match returns `null`**, not an empty list. A branch added without a store code won't match either, so compare the address and phone number before creating anything.
- **After a timeout,** look up the store code before you retry. The location may have been created even though the response never arrived.
- **No Yelp row** in the premium listings means no link yet, and no way to tell pending from failed. Check the location and the sites selected for it. Call a listing live only after you open its URL and check the address and phone number.
- **An empty reviews list** means that request returned no Yelp reviews. It does not say whether the store has reviews on Yelp.

## Plans

Sending listings to Yelp needs the Enterprise plan and the paid Yelp add-on. Reading Yelp reviews needs Growth or Enterprise, with the location's Yelp page URL set in its review settings. Replying to Yelp reviews also needs the add-on. Review collection runs in the background after the Yelp page URL is set. Listings API does not create or claim the Yelp for Business page.

Never commit `.env` or a real key.
