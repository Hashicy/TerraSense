from qgis.core import *
from qgis.PyQt.QtGui import QColor
from pathlib import Path
import os
Q='/Applications/QGIS-final-4_0_3.app/Contents'
QgsApplication.setPrefixPath(Q+'/Resources/qgis',True)
QgsApplication.setPluginPath(Q+'/PlugIns/qgis')
app=QgsApplication([],False)
app.initQgis()
p=QgsProject.instance()
import shutil
assert p.read(str(Path('../gis/TerraSense_Portable.qgz').resolve()))
for node in p.layerTreeRoot().findLayers():node.setItemVisibilityChecked(False)
for name in ['True colour','False colour','NDVI']:
 src=p.createAttachedFile(name+'.tif')
 shutil.copyfile(name+'.tif',src)
 l=QgsRasterLayer(src,name+' | 23 May 2019')
 assert l.isValid()
 if name=='NDVI':
  f=QgsColorRampShader()
  f.setColorRampType(Qgis.ShaderInterpolationMethod.Linear)
  f.setColorRampItemList([QgsColorRampShader.ColorRampItem(v,QColor(c),str(v)) for v,c in [(-1,'#19385c'),(0,'#a2c6da'),(.2,'#bb8354'),(.4,'#f6e3a0'),(.6,'#a9ce68'),(.8,'#27804b'),(1,'#003a2a')]])
  sh=QgsRasterShader(-1,1)
  sh.setRasterShaderFunction(f)
  rr=QgsSingleBandPseudoColorRenderer(l.dataProvider(),1,sh)
  rr.setClassificationMin(-1)
  rr.setClassificationMax(1)
  l.setRenderer(rr)
 p.addMapLayer(l)
 node=p.layerTreeRoot().findLayer(l.id())
 node.setExpanded(name=='NDVI')
 node.setItemVisibilityChecked(name=='NDVI')
path=str(Path('../gis/TerraSense_Spectral.qgz').resolve())
assert p.write(path) and p.read(path) and len(p.mapLayers())==8 and all(l.isValid() for l in p.mapLayers().values())
os._exit(0)
