from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent
def samples(split,cutoff=None):
    """Yield one patch at a time. cutoff is inclusive YYYYMMDD."""
    if split not in ('train','validation','test'): raise ValueError(split)
    for path in sorted((ROOT/split).glob('*.npz')):
        with np.load(path,allow_pickle=False) as z:
            dates=z['dates']
            keep=dates<=int(cutoff) if cutoff else np.ones(len(dates),bool)
            if not keep.any():raise ValueError(f'No observations for {path.stem} by {cutoff}')
            y=z['labels']
            yield dict(id=int(path.stem),dates=dates[keep],image=z['s2'][keep],labels=y,crop_mask=(y>0)&(y<19))
