from sklearn.linear_model import LogisticRegression
from .common import run

if __name__=='__main__':
    run('logistic',lambda: LogisticRegression(C=1.0,solver='lbfgs',max_iter=1000,tol=1e-4))
