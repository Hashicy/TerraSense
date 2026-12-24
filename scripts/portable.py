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
root=Path(__file__).resolve().parents[1]/'gis'
for name in ['crop_ids','S1A_median_channel0','S1A_overlay','S2_median_channel0','S2_overlay']:
 import shutil
 src=p.createAttachedFile(name+'.tif')
 shutil.copyfile(root/(name+'.tif'),src)
 l=QgsRasterLayer(src,name)
 assert l.isValid() and l.crs().authid()=='EPSG:2154',l.error().summary()
 if name=='crop_ids':
  colors=['#28364a','#f3c451','#e7766c','#78cba1','#9982bf','#4bbdd6','#dc863b','#878787']
  classes=[QgsPalettedRasterRenderer.Class(i,QColor(c),str(i)) for i,c in zip([0,1,3,4,12,13,14,19],colors)]
  l.setRenderer(QgsPalettedRasterRenderer(l.dataProvider(),1,classes))
 p.addMapLayer(l)
 node=p.layerTreeRoot().findLayer(l.id())
 node.setItemVisibilityChecked(name=='S2_overlay')
 node.setExpanded(False)
p.setCrs(l.crs())
p.viewSettings().setDefaultViewExtent(QgsReferencedRectangle(l.extent().buffered(45),l.crs()))
path=str(Path(root/'TerraSense_Portable.qgz').resolve())
assert p.write(path)
assert p.read(path) and len(p.mapLayers())==5 and all(x.isValid() for x in p.mapLayers().values())
print('Verified',path,flush=True)
os._exit(0)
