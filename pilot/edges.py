from dataset import samples,ROOT
import numpy as np,csv
with (ROOT/'alignment.csv').open('w',newline='') as f:
 w=csv.writer(f)
 w.writerow(['split','patch','axis','boundary_pairs','best_shift_px','zero_ratio','best_ratio','review'])
 for split in ['train','validation','test']:
  for a in samples(split):
   for axis in [0,1]:
    mask=np.diff(a['labels'],axis=axis)[5:-5,5:-5]!=0
    g=np.abs(np.diff(a['image'][:,2].astype('float32'),axis=axis+1)).mean(0)
    ratios=[np.roll(g,j,axis=axis)[5:-5,5:-5][mask].mean()/g[5:-5,5:-5].mean() for j in range(-4,5)]
    best=np.argmax(ratios)-4
    w.writerow([split,a['id'],['vertical','horizontal'][axis],mask.sum(),best,ratios[4],max(ratios),abs(best)>1 or ratios[4]<1.05])
