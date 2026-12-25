"""Build one self-contained QGIS comparison per pilot patch and verify every overlay."""
import csv,json,os,shutil
from pathlib import Path
from qgis.core import (QgsApplication,QgsProject,QgsRasterLayer,QgsPalettedRasterRenderer,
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
projects=base/'projects'
projects.mkdir(exist_ok=True)
renders=base.parent/'data/radar/renders'
renders.mkdir(exist_ok=True)
titles={'edges':'Label transitions','S1A':'S1 ascending','S1D':'S1 descending','S2':'S2 optical'}
def render(layers,extent):
    settings=QgsMapSettings()
    settings.setLayers(layers)
    settings.setDestinationCrs(p.crs())
    settings.setExtent(extent)
    settings.setOutputSize(QSize(320,320))
    settings.setBackgroundColor(QColor('#f5f7fa'))
    job=QgsMapRendererParallelJob(settings)
    job.start()
    job.waitForFinished()
    assert not job.errors()
    return job.renderedImage()

with (base/'qgis_checks.csv').open('w',newline='') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['patch','sensor','crs','gray_levels','overlay_samples','extent_match'])
    for pid in sorted(json.loads((base.parent/'pilot/ids.json').read_text())):
        p.clear()
        for k,name in titles.items():
            src=p.createAttachedFile(k+'.tif')
            shutil.copyfile(base.parent/f'data/radar/{pid}/{k}.tif',src)
            layer=QgsRasterLayer(src,name)
            assert layer.isValid()
            if k=='edges':
                entries=[QgsPalettedRasterRenderer.Class(0,QColor(0,0,0,0),'Interior'),
                         QgsPalettedRasterRenderer.Class(1,QColor('#ffbd17'),'Class change')]
                layer.setRenderer(QgsPalettedRasterRenderer(layer.dataProvider(),1,entries))
            p.addMapLayer(layer,False)
            node=p.layerTreeRoot().addLayer(layer)
            node.setExpanded(False)
            node.setItemVisibilityChecked(k in ('edges','S1A'))
        p.setCrs(layer.crs())
        p.viewSettings().setDefaultViewExtent(QgsReferencedRectangle(layer.extent().buffered(30),layer.crs()))
        path=str(projects/f'Radar_{pid}.qgz')
        assert p.write(path)
        p.clear()
        assert p.read(path) and len(p.mapLayers())==4
        bykey={k:p.mapLayersByName(n)[0] for k,n in titles.items()}
        extent=bykey['S2'].extent()
        for l in bykey.values():
            assert l.isValid() and l.crs().authid()=='EPSG:2154' and l.extent()==extent
        for key in ['S2','S1A','S1D']:
            image=render([bykey['edges'],bykey[key]],extent)
            assert image.save(str(renders/f'{pid}_{key}.png'))
            pixels=[image.pixelColor(x,y) for x in range(0,320,3) for y in range(0,320,3)]
            gray=len({c.red() for c in pixels if c.red()==c.green()==c.blue()})
            yellow=sum(c.red()>230 and c.blue()<60 for c in pixels)
            assert gray>15 and yellow>5,(pid,key,gray,yellow)
            w.writerow([pid,key,'EPSG:2154',gray,yellow,True])
        print(pid,'verified',flush=True)
p.clear()
os._exit(0)
