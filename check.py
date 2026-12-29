"""Local checks on every branch file before anything is sent. Sends nothing.
Usage: python3 check.py            (checks the files)
       python3 check.py --for-submit  (also refuses sample data; submit.sh runs this first)"""
import json, re, sys
from pathlib import Path

for_submit = '--for-submit' in sys.argv
SAMPLE = re.compile(r'\.example\b|\bexample\b|\bdemo\b', re.I)


def stop(path, why):
    sys.exit(f'{path}: {why}. No requests sent.')


files = sorted(Path('.').glob('branch-*.json'))
if not files:
    sys.exit('No branch-*.json files found. No requests sent.')

seen = set()
for path in files:
    try:
        row = json.loads(path.read_text())['input']
    except (ValueError, KeyError, TypeError):
        stop(path, 'not a valid branch file')
    missing = [k for k in ('storeId', 'name', 'street', 'city', 'stateIso', 'postalCode', 'countryIso', 'phone', 'subCategoryId', 'description')
               if not str(row.get(k) or '').strip()]
    if missing:
        stop(path, 'missing ' + ', '.join(missing))
    code = str(row.get('storeId') or '').strip()
    if not code or code in seen:
        stop(path, 'missing or repeated store code')
    seen.add(code)
    if row.get('enabledSiteIds') != [2]:
        stop(path, 'enabledSiteIds must be [2] (Yelp only); leaving it out sends to every site on the plan')
    if row.get('countryIso') != 'US':
        stop(path, 'countryIso must be US')
    if len(str(row.get('description') or '').strip()) < 200:
        stop(path, 'description is under 200 characters')
    phone = str(row.get('phone') or '')
    if not re.fullmatch(r'[2-9][0-9]{9}', phone):
        stop(path, 'phone must be 10 digits')
    if for_submit:
        text = ' '.join(str(row.get(k) or '') for k in ('name', 'street', 'bizUrl', 'description'))
        if SAMPLE.search(text) or phone[3:7] == '5550':
            stop(path, 'sample data found (example/demo text or a 555-01xx number)')
    print(code, ' | ', str(row.get('street')).ljust(24), ' | Yelp only')

if for_submit:
    if not Path('verify.py').is_file():
        sys.exit('verify.py is missing. No requests sent.')
    print(len(seen), 'files passed. Ready to send.')
else:
    print(len(seen), 'files checked locally. No submissions sent.')
