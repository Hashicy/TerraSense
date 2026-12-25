"""Run using QGIS 4 Python. Build portable projects and render each embedded layer."""
import csv,os,shutil
from pathlib import Path
from qgis.core import (QgsApplication,QgsProject,QgsRasterLayer,QgsPalettedRasterRenderer,
    QgsColorRampShader,QgsRasterShader,QgsSingleBandPseudoColorRenderer,Qgis,
    QgsReferencedRectangle,QgsMapSettings,QgsMapRendererParallelJob)
from qgis.PyQt.QtGui import QColor
from qgis.PyQt.QtCore import QSize

base=Path(__file__).resolve().parent
if 'QGIS_CONTENTS' in os.environ:
    q=os.environ['QGIS_CONTENTS']
    QgsApplication.setPrefixPath(q+'/Resources/qgis',True)
    QgsApplication.setPluginPath(q+'/PlugIns/qgis')
app=QgsApplication([],False)
app.initQgis()
p=QgsProject.instance()
with (base.parent/'pilot/classes.csv').open() as f:
    crops=[r['name'] for r in csv.DictReader(f)][1:19]
colors='23875f e8b04c e56a35 97743c ead932 b49c62 f6cd78 864b99 c45279 87bccc c4aa89 5587c2 8b4c38 91c85d 4ab5ac 245831 727bb6 c68cbf'.split()
def style(layer,kind):
    provider=layer.dataProvider()
    if kind in ('Truth','Prediction','Error'):
        palette=enumerate(zip(['Correct','Incorrect'],['16796f','e14a2b'])) if kind=='Error' else enumerate(zip(crops,colors),1)
        classes=[QgsPalettedRasterRenderer.Class(i,QColor('#'+c),name) for i,(name,c) in palette]
        layer.setRenderer(QgsPalettedRasterRenderer(provider,1,classes))
    else:
        ramp=('f7fbff b8dff1 5db2cf 2174ac 08306b' if kind=='Confidence' else 'fff8e8 ffc66a f47d4e b53779 490b60').split()
        fn=QgsColorRampShader()
        fn.setColorRampType(Qgis.ShaderInterpolationMethod.Linear)
        fn.setColorRampItemList([QgsColorRampShader.ColorRampItem(i/4,QColor('#'+c),str(i/4)) for i,c in enumerate(ramp)])
        shader=QgsRasterShader(0,1)
        shader.setRasterShaderFunction(fn)
        renderer=QgsSingleBandPseudoColorRenderer(provider,1,shader)
        renderer.setClassificationMin(0)
        renderer.setClassificationMax(1)
        layer.setRenderer(renderer)

def add(group,file,title,kind,on=False):
    path=p.createAttachedFile(file.name)
    shutil.copyfile(file,path)
    layer=QgsRasterLayer(path,title)
    assert layer.isValid(),file
    style(layer,kind)
    p.addMapLayer(layer,False)
    node=group.addLayer(layer)
    node.setExpanded(False)
    node.setItemVisibilityChecked(on)
    return layer

def verify(layer):
    assert layer.isValid() and layer.crs().authid()=='EPSG:2154'
    s=QgsMapSettings()
    s.setLayers([layer])
    s.setDestinationCrs(layer.crs())
    s.setExtent(layer.extent())
    s.setOutputSize(QSize(160,160))
    s.setBackgroundColor(QColor(0,0,0,0))
    job=QgsMapRendererParallelJob(s)
    job.start()
    job.waitForFinished()
    im=job.renderedImage()
    assert not job.errors() and not im.isNull(),layer.name()
    visible=sum(im.pixelColor(x,y).alpha()>0 for x in range(0,160,3) for y in range(0,160,3))
    assert 0<visible<54*54,layer.name()
    return visible

dest=base/'projects'
dest.mkdir(exist_ok=True)
with (base/'qgis_checks.csv').open('w',newline='') as log:
    w=csv.writer(log,lineterminator='\n')
    w.writerow(['patch','layer','opaque_samples_of_2916'])
    for folder in sorted((base/'rasters').iterdir()):
        if not folder.is_dir():continue
        p.clear()
        root=p.layerTreeRoot()
        truth=add(root,folder/'truth.tif','Ground truth','Truth')
        p.setCrs(truth.crs())
        p.viewSettings().setDefaultViewExtent(QgsReferencedRectangle(truth.extent().buffered(35),truth.crs()))
        for key,title in [('logistic','Logistic'),('logistic_balanced','Weighted logistic'),('forest','Forest'),('forest_balanced','Weighted forest')]:
            group=root.addGroup(title)
            group.setExpanded(key=='logistic')
            for date,month in [(20190630,'Jun'),(20190331,'Mar'),(20190430,'Apr'),(20190531,'May'),(20190731,'Jul'),(20191031,'Oct')]:
                sub=group.addGroup(f'{month} 2019')
                sub.setExpanded(date==20190630)
                for kind in ('Prediction','Error','Confidence','Entropy'):
                    add(sub,folder/f'{key}_{date}_{kind.lower()}.tif',f'{kind} | {title} | {month}',kind,
                        key=='logistic' and date==20190630 and kind=='Prediction')
        path=str(dest/f'TerraSense_{folder.name}.qgz')
        assert p.write(path)
        p.clear()
        assert p.read(path) and len(p.mapLayers())==97
        for l in p.mapLayers().values():
            w.writerow([folder.name,l.name(),verify(l)])
        print(folder.name,'97 verified',flush=True)
p.clear()
os._exit(0)
