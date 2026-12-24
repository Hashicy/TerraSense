import json,random,math
from pathlib import Path
out=Path(__file__).resolve().parent
data=json.load(open(out.parent/'data/raw/metadata.geojson'))['features']
rng=random.Random(30000)
def box(f):
 coords=f['geometry']['coordinates']
 while isinstance(coords[0][0],list):coords=coords[0]
 x,y,*_=zip(*coords)
 return min(x),min(y),max(x),max(y)
def gap(a,b):
 x,y,X,Y=box(a);u,v,U,V=box(b)
 return math.hypot(max(0,x-U,u-X),max(0,y-V,v-Y))
if __name__=='__main__':
 chosen=[]
 for fold in [2,1,3,4,5]:
  for tile in sorted(set(f['properties']['TILE'] for f in data)):
   pool=[f for f in data if f['properties']['Fold']==fold and f['properties']['TILE']==tile and all(gap(f,g)>1500 for g in chosen)]
   chosen.append(next((f for f in pool if f['properties']['ID_PATCH']==30000),rng.choice(pool)))
 ids=[f['properties']['ID_PATCH'] for f in chosen]
 print(ids)
 (out/'ids.json').write_text(json.dumps(ids))
