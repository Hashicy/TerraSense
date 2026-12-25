"""Verify every saved model and compare class weighting on paired validation pixels."""
import csv
from pathlib import Path
import joblib
import numpy as np
from sklearn.metrics import confusion_matrix, f1_score, jaccard_score, recall_score
from baselines.common import DATES, RESULTS, MODELS, ROOT, matrix

OUT = Path(__file__).resolve().parent / 'results'
KEYS = ['logistic','logistic_balanced','forest','forest_balanced']
LABELS = ['Logistic regression','Weighted logistic regression','Random forest','Weighted random forest']

def save(name,header,rows):
    with (OUT/name).open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(header.split())
        w.writerows(rows)

def evaluate():
    OUT.mkdir(exist_ok=True)
    with (ROOT/'pilot/classes.csv').open() as f:
        classes=list(csv.DictReader(f))[1:19]
    names=[r['name'] for r in classes]
    rare=np.array([int(r['train'])/111859 < .02 for r in classes])
    summary,detail,patches,errors,features=[],[],[],[],[]
    for date in DATES:
        X,y,ids,cols=matrix(date,'validation')
        supported=np.unique(y)
        for key in KEYS:
            stem=MODELS/f'{key}_{date}'
            model=joblib.load(stem.with_suffix('.joblib'))
            assert model.class_weight==('balanced' if key.endswith('balanced') else None)
            pred=model.predict(X)
            with np.load(stem.with_suffix('.npz')) as z:
                for k,a in [('truth',y),('pred',pred),('patch',ids),('names',cols)]:
                    np.testing.assert_array_equal(z[k],a)
            cm=confusion_matrix(y,pred,labels=np.arange(1,19))
            np.testing.assert_array_equal(cm,np.loadtxt(RESULTS/f'{key}_{date}.csv',delimiter=','))
            actual,calls,tp=cm.sum(1),cm.sum(0),cm.diagonal()
            keep=actual>0
            f1=2*tp[keep]/(actual[keep]+calls[keep])
            opts=dict(labels=supported,average='macro',zero_division=0)
            scores=[np.mean(y==pred),f1.mean(),jaccard_score(y,pred,**opts),recall_score(y,pred,**opts)]
            np.testing.assert_allclose(scores[1],f1_score(y,pred,**opts))
            original=np.loadtxt(RESULTS/f'{key}.csv',delimiter=',',skiprows=1)
            np.testing.assert_allclose(scores,original[original[:,0]==date,1:5][0])
            summary.append([date,key,*scores,f1[rare[keep]].mean(),calls[~keep].sum()])
            for i,(a,b,t) in enumerate(zip(actual,calls,tp)):
                detail.append([date,key,names[i],a,b,t,t/b if b else '',t/a if a else '',
                               2*t/(a+b) if a else '',t/(a+b-t) if a else ''])
            off=cm.copy()
            np.fill_diagonal(off,0)
            for i,j in zip(*np.nonzero(off)):
                errors.append([date,key,names[i],names[j],off[i,j],off[i,j]/actual[i]])
            for pid in np.unique(ids):
                mask=ids==pid
                patches.append([date,key,pid,mask.sum(),np.mean(y[mask]==pred[mask])])
            if hasattr(model,'coef_'):
                for crop,row in zip(names,model.coef_):
                    features.extend([date,key,crop,c,v] for c,v in zip(cols,row))
            else:
                features.extend([date,key,'all',c,v] for c,v in zip(cols,model.feature_importances_))
    save('scores.csv','date model accuracy macro_f1 miou balanced_accuracy minority_f1 absent_predictions',summary)
    save('classes.csv','date model crop actual predicted correct precision recall f1 iou',detail)
    save('patches.csv','date model patch support accuracy',patches)
    save('errors.csv','date model actual predicted count fraction_of_actual',sorted(errors,key=lambda r:-r[4]))
    save('features.csv','date model crop feature coefficient_or_impurity_importance',features)

if __name__=='__main__':
    evaluate()
