import unittest
import numpy as np
from .features import extract,fit,transform
from .screen import screen

class OpticalTests(unittest.TestCase):
    def setUp(self):
        self.dates=np.array([20190501,20190511,20190531,20190610])
        self.x=np.full((4,10,128,128),500,dtype=np.float32)
        self.x[:,6]=1500

    def test_future(self):
        a=extract(self.x,self.dates,20190531)
        self.x[-1]=9999
        b=extract(self.x,self.dates,20190531)
        for x,y in zip(a,b):
            np.testing.assert_equal(x,y)
        self.assertEqual(len(a[2]),3)

    def test_screen(self):
        self.x[0,0,0,0]=2500
        self.x[0,:,0,1]=50
        self.x[0,:,0,2]=0
        self.x[3,0]=990
        _,_,q,rejected=screen(self.x,self.dates,20190610)
        np.testing.assert_equal(q[0,0,:3],[2,3,1])
        self.assertTrue(rejected[3])
        self.assertTrue((q[3]==4).all())

    def test_irregular_dates(self):
        # NDVI 0, 0.2, 0.6 at offsets 0, 10, 30 days.
        self.x[:3,6]=np.array([500,750,2000])[:,None,None]
        grid,names,*_=extract(self.x,self.dates,20190602)
        f=dict(zip(names,grid[0,0]))
        self.assertAlmostEqual(f['NDVI_slope_per_day'],.02)
        self.assertAlmostEqual(f['NDVI_latest'],.6)
        self.assertEqual(f['days_since_valid'],2)

    def test_missing(self):
        self.x[:,:,0,0]=0
        self.x[1:,:,0,1]=0
        grid,names,*_=extract(self.x,self.dates,20190610)
        self.assertEqual(grid[0,0,names.index('valid_count')],0)
        self.assertTrue(np.isnan(grid[0,0,names.index('NDVI_latest')]))
        self.assertTrue(np.isnan(grid[0,1,names.index('NDVI_slope_per_day')]))
        self.assertTrue(np.isfinite(transform(grid,fit(grid.reshape(-1,len(names))))).all())
