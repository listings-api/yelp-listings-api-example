"""Prints store code, phone and street for each branch file."""
import glob, json

print('Store code     Phone          Branch')
for file in sorted(glob.glob("branch-*.json")):
    r = json.load(open(file))["input"]
    print(r["storeId"].ljust(14), r["phone"].ljust(14), r["street"])
