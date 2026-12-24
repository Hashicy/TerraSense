from select_patches import *
from dataset import samples
import numpy as np,csv,itertools,datetime,hashlib
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ids=json.load(open(out/'ids.json'))
fs={f['properties']['ID_PATCH']:f for f in data if f['properties']['ID_PATCH'] in ids}
assert len(fs)==len(set(ids))==20
splits=['train','validation','test']
def split(i):return splits[max(0,fs[i]['properties']['Fold']-3)]
pairs=[(gap(fs[i],fs[j]),i,j) for i,j in itertools.combinations(ids,2)]
assert min(pairs)[0]>1500
print('min distances',min(pairs),min(t for t in pairs if split(t[1])!=split(t[2])))
raw=out.parent/'data/raw'
names='Background|Meadow|Soft winter wheat|Maize|Winter barley|Winter rapeseed|Spring barley|Sunflower|Grapevine|Beet|Winter triticale|Winter durum wheat|Fruits, vegetables & flowers|Potatoes|Leguminous fodder|Soybeans|Orchard|Mixed cereal|Sorghum|Void'.split('|')
counts=np.zeros((3,20),int)
presence=counts.copy()
seen=set()
rows=[]
for i in ids:
 f=fs[i];p=f['properties'];s=split(i);k=splits.index(s)
 assert len(f['geometry']['coordinates'])==1
 dates=np.array([int(p['dates-S2'][str(j)]) for j in range(len(p['dates-S2']))])
 for d in dates:datetime.datetime.strptime(str(d),'%Y%m%d')
 assert (np.diff(dates)>0).all()
 x=np.load(raw/f'S2_{i}.npy',allow_pickle=False)
 y=np.load(raw/f'TARGET_{i}.npy',allow_pickle=False)[0]
 assert x.shape==(len(dates),10,128,128) and np.isfinite(x).all() and x.any()
 assert y.shape==(128,128) and y.dtype.kind in 'ui' and y.min()>=0 and y.max()<=19
 h=hashlib.sha256(x.tobytes()).hexdigest()
 assert h not in seen
 seen.add(h)
 c=np.bincount(y.ravel(),minlength=20);assert c[1:19].sum()>0
 counts[k]+=c;presence[k]+=c>0
 (out/s).mkdir(exist_ok=True)
 path=out/s/f'{i}.npz'
 np.savez_compressed(path,s2=x,dates=dates,labels=y)
 with np.load(path) as z:
  assert all(np.array_equal(z[key],a) for key,a in [('s2',x),('dates',dates),('labels',y)])
 rows.append([i,s,p['Fold'],p['TILE'],len(dates),dates[0],dates[-1],c[1:19].sum(),c[0],c[19],h,*c[1:19]])
def save(file,head,body):
 with (out/file).open('w',newline='') as f:
  w=csv.writer(f);w.writerow(head);w.writerows(body)
save('manifest.csv','id split fold tile dates first last crop background void s2_sha256'.split()+names[1:19],rows)
save('classes.csv',['id','name',*splits,'train_patches','validation_patches','test_patches','train_crop_pct'],[[j,n,*counts[:,j],*presence[:,j],round(100*counts[0,j]/counts[0,1:19].sum(),3) if 0<j<19 else ''] for j,n in enumerate(names)])
for s in splits:
 loaded=[a['id'] for a in samples(s,20190531)]
 assert loaded==sorted(i for i in ids if split(i)==s)
print('observations',sum(r[4] for r in rows),'crop',counts[:,1:19].sum(1),'background',counts[:,0],'void',counts[:,19])
print('coverage',(counts[:,1:19]>0).sum(1))
print('unsupported pixels',counts[:,(counts[0]==0)].sum(1))
order=np.argsort(-counts[0,1:19])+1
fig,ax=plt.subplots(figsize=(10,7))
v=counts[0,order]
ax.barh(range(18),v,color='#12756a')
ax.set_yticks(range(18),[names[j] for j in order]);ax.invert_yaxis()
for j,a in enumerate(v):ax.text(a+v.max()*.015,j,f'{a:,}   ({100*a/v.sum():.2f}%)',va='center',fontsize=9)
ax.set_xlim(0,v.max()*1.36);ax.set_xticks([]);ax.spines[:].set_visible(False);ax.tick_params(length=0)
ax.set_title('Training pixels by crop class  /  12 patches',loc='left',pad=18,weight='bold',fontsize=15)
fig.tight_layout();fig.savefig(out/'imbalance.png',dpi=145)
