from sklearn.ensemble import RandomForestClassifier
from .common import run

if __name__=='__main__':
    run('forest',lambda: RandomForestClassifier(n_estimators=100,min_samples_leaf=5,
                                                max_features='sqrt',random_state=42,n_jobs=4))
