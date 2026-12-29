"""Checks one create response: it went through, an ID came back, and the store code matches the file sent."""
import json, sys
from pathlib import Path

request = json.loads(Path(sys.argv[1]).read_text())['input']
body = json.loads(Path(sys.argv[2]).read_text())
result = (body.get('data') or {}).get('createLocation') or {}
item = result.get('location') or {}
if (body.get('error') or body.get('errors') or result.get('errors') or result.get('success') is not True
        or not item.get('id') or item.get('storeId') != request['storeId']):
    sys.exit('Stop and check this store before sending the next one.')
print(item['storeId'], item['id'])
