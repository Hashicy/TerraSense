"""June diagnostic. Removing counts alone cannot isolate all tile effects."""
import csv
import numpy as np
from sklearn.base import clone
from sklearn.metrics import confusion_matrix
from threadpoolctl import threadpool_limits
import joblib
from .evaluate import OUT, KEYS, MODELS, matrix
from baselines.common import metrics

if __name__=='__main__':
    X,y,_,cols=matrix(20190630,'train')
    V,v,_,_=matrix(20190630,'validation')
    keep=~np.isin(cols,['valid_count','valid_fraction','days_since_valid'])
    assert keep.sum()==18
    with (OUT/'availability.csv').open('w',newline='') as f,threadpool_limits(limits=1,user_api='blas'):
        w=csv.writer(f,lineterminator='\n')
        w.writerow('model features accuracy macro_f1 miou balanced_accuracy'.split())
        for key in ('logistic','forest'):
            model=joblib.load(MODELS/f'{key}_20190630.joblib')
            reduced=clone(model).fit(X[:,keep],y)
            for pred,n in [(model.predict(V),21),(reduced.predict(V[:,keep]),18)]:
                w.writerow([key,n,*metrics(confusion_matrix(v,pred,labels=np.arange(1,19)))])
