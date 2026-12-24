import numpy as np,rasterio as rio,json
a=np.load('../data/raw/S2_30000.npy').astype('float32')
d=next(x['properties']['dates-S2'] for x in json.load(open('../data/raw/metadata.geojson'))['features'] if x['properties']['ID_PATCH']==30000)
i=next(int(k) for k,v in d.items() if int(v)==20190523)
b,g,r,n=a[i,[0,1,2,6]]
with rio.open('../gis/crop_ids.tif') as f: grid=dict(transform=f.transform,crs=f.crs)
def save(name,x):
 with rio.open(name+'.tif','w',driver='GTiff',count=len(x),height=128,width=128,dtype=x.dtype,**grid,**({'photometric':'RGB'} if len(x)==3 else {'nodata':-9999})) as f:
  f.write(x)
  f.update_tags(date='2019-05-23',patch='30000',source='PASTIS-R')
def stretch(x,lo,hi):
 return (255*np.clip((x-lo)/(hi-lo),0,1)**0.72).astype('uint8')
save('True colour',stretch(np.stack([r,g,b]),100,2050))
save('False colour',np.stack([stretch(n,800,5500),stretch(r,150,2600),stretch(g,200,2300)]))
ok=(r+n>0)&(r>=0)&(n>=0)
v=np.divide(n-r,n+r,out=np.full_like(n,-9999),where=ok)
save('NDVI',v[None])
print(ok.sum(),np.percentile(v[ok],[0,50,100]))
for y,x in [(50,15),(50,70),(90,90),(80,45),(35,100)]:print(y,x,r[y,x],n[y,x],v[y,x])
