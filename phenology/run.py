import matplotlib;matplotlib.use("Agg")
import numpy as np,json,csv,rasterio as rio
from pathlib import Path
from datetime import datetime
from matplotlib import pyplot as plt, dates as md
out=Path(__file__).resolve().parent
raw=out.parent/'data/raw'
a=np.load(raw/'S2_30000.npy').astype('float32')
y=np.load(raw/'TARGET_30000.npy')[0]
d=next(x['properties']['dates-S2'] for x in json.load(open(raw/'metadata.geojson'))['features'] if x['properties']['ID_PATCH']==30000)
dates=[datetime.strptime(str(d[str(i)]),'%Y%m%d') for i in range(len(d))]
assert len(dates)==len(a)==46 and dates==sorted(set(dates))
b,g,r,n,s=a[:,[0,1,2,6,8]].transpose(1,0,2,3)
names={1:'Meadow',3:'Maize',4:'Winter barley',12:'Fruits, vegetables & flowers',13:'Potatoes',14:'Leguminous fodder'}
valid=(r>=0)&(n>=0)&(r+n>0)
v=np.divide(n-r,n+r,out=np.full_like(n,np.nan),where=valid)
# Exploratory full-season references only. Never use for early-season evaluation.
cloud=(b>1800)|((b>1000)&(b>1.65*np.median(b,0))&(g>1000)&(b>.75*r))
dark=(b<=0)|((n<.55*np.median(n,0))&(s<.65*np.median(s,0))&(g<.75*np.median(g,0)))
q=np.select([~valid,cloud,dark],[1,2,3],0).astype('uint8')
scene=(((q!=0)|((b>1000)&(b>1.65*np.median(b,0))&(g>1000))).mean((1,2))>.4)|(np.median(b,(1,2))>950)
q[(q==0)&scene[:,None,None]]=4
clean=np.where(q==0,v,np.nan)
with rio.open(out.parent/'gis/crop_ids.tif') as f: grid=dict(transform=f.transform,crs=f.crs)
for key,x in [('raw',v),('screened',clean),('flags',q)]:
 with rio.open(out/(key+'.tif'),'w',driver='GTiff',height=128,width=128,count=46,dtype=x.dtype,compress='deflate',nodata=None if key=='flags' else -9999,**grid) as f:
  f.write(np.nan_to_num(x,nan=-9999))
  for i,t in enumerate(dates):f.set_band_description(i+1,t.date().isoformat())
 with rio.open(out/(key+'.tif')) as f:assert np.array_equal(f.read(),np.nan_to_num(x,nan=-9999))
def table(name,fields,rows):
 with (out/name).open('w',newline='') as f:
  w=csv.writer(f);w.writerow(fields.split());w.writerows(rows)
table('quality.csv','date kept invalid bright dark scene_excluded scene_rejected',[[t.date(),*np.bincount(z.ravel(),minlength=5),bool(k)] for t,z,k in zip(dates,q,scene)])
print('scene exclusions',sum(scene),'kept pixels',np.sum(q==0),'invalid',np.sum(~valid))
fig,axes=plt.subplots(3,2,figsize=(13,10))
rows=[]
for ax,(c,label),color in zip(axes.flat,names.items(),['#087968','#b04b17','#4365b0','#823c76','#00749a','#636b19']):
 mask=y==c
 vals=[];rawvals=[];lo=[];hi=[]
 for t,z,u in zip(dates,v[:,mask],clean[:,mask]):
  z=z[np.isfinite(z)];u=u[np.isfinite(u)]
  rawvals.append(np.median(z) if len(z) else np.nan)
  stats=np.percentile(u,[25,50,75]) if len(u)>=mask.sum()/2 else [np.nan]*3
  lo.append(stats[0]);vals.append(stats[1]);hi.append(stats[2])
  rows.append([t.date(),c,label,mask.sum(),len(z),len(u),rawvals[-1],*stats])
 j=np.nanargmax(vals)
 print(label,np.isfinite(vals).sum(),dates[j].date(),round(vals[j],3), 'May23',round(vals[24],3),'Aug21',round(vals[37],3))
 ax.fill_between(dates,lo,hi,color=color,alpha=.14)
 ax.plot(dates,rawvals,'x',color='#949da8',ms=5)
 ax.plot(dates,vals,'o-',color=color,lw=1.8,ms=4)
 ax.set_title(f'{label}  ·  {mask.sum():,} pixels',loc='left',fontsize=13,weight='bold',color=color)
 ax.set_ylim(-.12,1);ax.set_yticks([0,.25,.5,.75,1])
 ax.xaxis.set_major_locator(md.MonthLocator(bymonth=[10,12,2,4,6,8]))
 ax.xaxis.set_major_formatter(md.DateFormatter('%b %y'))
 ax.grid(axis='y',alpha=.22);ax.spines[:].set_visible(False);ax.tick_params(length=0,pad=5,labelsize=9)
fig.subplots_adjust(left=.06,right=.98,top=.875,bottom=.085,hspace=.48,wspace=.15)
fig.text(.06,.95,'Seasonal greenness by crop class',fontsize=23,weight='bold',color='#173749')
fig.text(.06,.914,'PASTIS-R   /   Patch 30000   •   September 2018 – October 2019   •   46 Sentinel-2 observations',fontsize=12)
fig.text(.06,.026,'NDVI     ×  Raw median      ●  Screened median      Shading  Middle 50% of retained pixels      Gaps  Insufficient coverage',fontsize=11)
fig.savefig(out/'growth.png',dpi=145)
table('curves.csv','date id class pixels valid retained raw_median screened_q25 screened_median screened_q75',rows)
