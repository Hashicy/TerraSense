import json,subprocess,sys,concurrent.futures as cf
ids=json.load(open('pilot/ids.json'))
def fetch(i):
 return subprocess.run([sys.executable,'fetch.py',f'TARGET_{i}.npy',f'S2_{i}.npy']).returncode
with cf.ThreadPoolExecutor(4) as pool:
 results=list(pool.map(fetch,ids))
failed = [i for i,r in zip(ids,results) if r]
if failed:
    raise SystemExit(f"Download failed for patches {failed}")
