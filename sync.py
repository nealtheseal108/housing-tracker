"""Rebuild data.json from the live claude.ai tracker's database export in .sync/ (written by Claude's ArtifactData tool)."""
import json, glob, os, sys, datetime
here = os.path.dirname(os.path.abspath(__file__))
def load(p):
    d = json.load(open(p))
    return d.get('data', d) if isinstance(d, dict) and 'data' in d and isinstance(d['data'], dict) else d
places = [load(p) for p in glob.glob(os.path.join(here, '.sync/places/*.json'))]
if len(places) < 5:
    sys.exit(f'only {len(places)} places exported; refusing to overwrite data.json')
logs = [load(p) for p in glob.glob(os.path.join(here, '.sync/log/*.json'))]
old = json.load(open(os.path.join(here, 'data.json')))
key = lambda p: (p.get('order', 999), p.get('name', ''))
ch = sorted([p for p in places if p.get('region') != 'mn'], key=key)
mn = sorted([p for p in places if p.get('region') == 'mn'], key=key)
new = dict(old)
new['chapel_hill'] = ch
new['minneapolis'] = dict(old['minneapolis'], options=mn)
new['changes'] = sorted(logs, key=lambda l: l.get('at', ''), reverse=True)[:25]
stamp = max([p.get('updated_at', '') for p in places] + [old.get('updated', '')])
new['updated'] = stamp
before = json.dumps({k: v for k, v in old.items() if k != 'synced_at'}, sort_keys=True)
after = json.dumps({k: v for k, v in new.items() if k != 'synced_at'}, sort_keys=True)
if before == after:
    print('no changes'); sys.exit(0)
new['synced_at'] = datetime.datetime.now().astimezone().isoformat(timespec='minutes')
json.dump(new, open(os.path.join(here, 'data.json'), 'w'), indent=1, ensure_ascii=False)
print(f'updated: {len(ch)} CH, {len(mn)} MN, {len(new["changes"])} changes')
