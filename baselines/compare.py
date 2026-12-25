"""Verify predictions against saved models, then plot the paired validation runs."""
import csv
import numpy as np
import joblib
import matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt
from sklearn.metrics import accuracy_score, f1_score, jaccard_score, recall_score
from .common import ROOT, RESULTS, MODELS, DATES, matrix

def compare():
    with (ROOT/'pilot/classes.csv').open() as f:
        crops = {int(r['id']):r['name'] for r in csv.DictReader(f)}
    scores = {}
    with (RESULTS/'per_class.csv').open('w',newline='') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow('model date id class actual predicted correct f1 iou'.split())
        for key in ('logistic','forest'):
            scores[key]=np.loadtxt(RESULTS/f'{key}.csv',delimiter=',',skiprows=1)
            np.testing.assert_equal(scores[key][:,0],DATES)
            for row,date in zip(scores[key],DATES):
                stem=MODELS/f'{key}_{date}'
                X,y,ids,names=matrix(date,'validation')
                with np.load(stem.with_suffix('.npz')) as z:
                    pred=z['pred']
                    for k,v in [('truth',y),('patch',ids),('names',names)]:
                        np.testing.assert_equal(z[k],v)
                model=joblib.load(stem.with_suffix('.joblib'))
                np.testing.assert_equal(model.predict(X),pred)
                labs=np.unique(y)
                opts=dict(labels=labs,average='macro',zero_division=0)
                measured=[accuracy_score(y,pred),f1_score(y,pred,**opts),
                          jaccard_score(y,pred,**opts),recall_score(y,pred,**opts)]
                np.testing.assert_allclose(measured,row[1:5])
                cm=np.zeros((18,18),int)
                np.add.at(cm,(y-1,pred-1),1)
                np.testing.assert_equal(cm,np.loadtxt(RESULTS/f'{key}_{date}.csv',delimiter=','))
                for i,(a,b,t) in enumerate(zip(cm.sum(1),cm.sum(0),cm.diagonal()),1):
                    writer.writerow([key,date,i,crops[i],a,b,t,2*t/(a+b) if a else '',
                                     t/(a+b-t) if a else ''])
                print(key,date,'absent class predictions',int((~np.isin(pred,labs)).sum()))
    fig,axes=plt.subplots(1,2,figsize=(11,4.5))
    for ax,col,title in zip(axes,[2,3],['Macro F1','Mean IoU']):
        for key,color,label,marker in [('logistic','#116962','Logistic regression','o'),
                                       ('forest','#c54b1b','Random forest','s')]:
            values=scores[key][:,col]*100
            ax.plot([3,4,5,6,7,10],values,color=color,lw=2.4,marker=marker,label=label)
        ax.set_xticks([3,4,5,6,7,10],['Mar','Apr','May','Jun','Jul','Oct'])
        ax.set_title(title+' (%)',loc='left',weight='bold')
        ax.grid(axis='y',alpha=.2)
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0)
    fig.legend(*axes[0].get_legend_handles_labels(),loc='upper center',ncol=2,frameon=False)
    fig.text(.05,.035,'2019 month-end cutoffs   /   4 validation patches   /   10 supported classes   /   October is retrospective',fontsize=10)
    fig.tight_layout(rect=(0,.08,1,.89))
    fig.savefig(RESULTS/'comparison.png',dpi=155)

if __name__=='__main__':
    compare()
