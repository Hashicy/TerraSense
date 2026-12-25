"""Fetch the paired PASTIS-R arrays and verify cached entries against the ZIP index."""
import json
import subprocess
import sys
import zlib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data'
IDS = json.loads((ROOT/'pilot/ids.json').read_text())
NAMES = [f'{orbit}_{pid}.npy' for pid in IDS for orbit in ('S1A','S1D')]

def fetch(name):
    path = DATA/'raw'/name
    for opts in [[],['--chunks']]:
        if path.exists():
            break
        subprocess.run([sys.executable,'fetch.py',*opts,name],cwd=ROOT)
    if not path.exists():
        return name
    with ZipFile(DATA/'directory.bin') as archive:
        info = archive.getinfo('PASTIS-R/DATA_'+name.split('_')[0]+'/'+name)
        if path.stat().st_size != info.file_size or zlib.crc32(path.read_bytes()) != info.CRC:
            return name
    print('Verified',name,flush=True)

if __name__=='__main__':
    if not (DATA/'directory.bin').exists():
        subprocess.run([sys.executable,'fetch.py'],cwd=ROOT,check=True)
    with ThreadPoolExecutor(5) as pool:
        failed = [name for name in pool.map(fetch,NAMES) if name]
    if failed:
        raise SystemExit(f'Failed or invalid files: {failed}')
