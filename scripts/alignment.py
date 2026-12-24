from pathlib import Path
import numpy as np,rasterio as rio
root=Path(__file__).resolve().parents[1]
def read(n):
 with rio.open(root/'gis'/(n+'.tif')) as f:
  assert f.crs.to_epsg()==2154 and f.shape==(128,128)
  grids.add((f.transform,f.bounds))
  return f.read()
grids=set()
y=read('crop_ids')[0]
assert np.array_equal(y,np.load(root/'data/raw/TARGET_30000.npy')[0])
for s in ('S2','S1A'):
 a=read(s+'_median_channel0')[0]
 assert np.array_equal(a,np.median(np.load(root/('data/raw/'+s+'_30000.npy'))[:,0].astype('float32'),axis=0))
 overlay=read(s+'_overlay')
 print(s,'median matches source')
 for axis in (1,0):
  edge=np.diff(y,axis=axis)!=0
  grad=np.abs(np.diff(a,axis=axis))
  m=edge[5:-5,5:-5]
  scores=[float(np.roll(grad,i,axis=axis)[5:-5,5:-5][m].mean()/grad[5:-5,5:-5].mean()) for i in range(-4,5)]
  print('Horizontal' if axis else 'Vertical',m.sum(),'edge pairs. Contrast ratios for shifts -4 through +4 pixels',np.round(scores,2),'peak',np.argmax(scores)-4)
assert len(grids)==1
print('All five grids match',grids)
print('Additional check using mean absolute differences over all dates, channels 0 and 1 separately')
for s in ('S1A','S2'):
 for c in (0,1):
  a=np.load(root/('data/raw/'+s+'_30000.npy'))[:,c].astype('float32')
  for axis in (1,0):
   m=(np.diff(y,axis=axis)!=0)[5:-5,5:-5]
   g=np.abs(np.diff(a,axis=axis+1)).mean(0)
   scores=[np.roll(g,i,axis=axis)[5:-5,5:-5][m].mean()/g[5:-5,5:-5].mean() for i in range(-4,5)]
   print(s,c,'horizontal' if axis else 'vertical',np.round(scores,3),'peak',np.argmax(scores)-4)
