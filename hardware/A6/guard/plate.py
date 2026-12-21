"""Package the divided cap and loose base after running guard.py."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from xml.etree import ElementTree as et
import trimesh
import numpy as np
assets=Path(__file__).resolve().parent
out=assets/'Portside-A6-Fit.3mf'
names=['Cap','Base']
p=['<?xml version="1.0" encoding="UTF-8"?><model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02"><metadata name="Title">Portside A6 • Dry fit</metadata><resources>']
for i,name in enumerate(names,1):
 m=trimesh.load(assets/(name+'.stl'))
 assert m.is_volume and m.body_count==1 and np.allclose(m.extents,[35.0,15.4,11.3 if i==1 else 1.45],atol=.04)
 p.append(f'<object id="{i}" type="model" name="Portside A6 {name}"><mesh><vertices>')
 p+=['<vertex x="%.6f" y="%.6f" z="%.6f"/>'%tuple(v) for v in m.vertices]
 p.append('</vertices><triangles>')
 p+=['<triangle v1="%d" v2="%d" v3="%d"/>'%tuple(f) for f in m.faces]
 p.append('</triangles></mesh></object>')
p.append('</resources><build><item objectid="1" transform="1 0 0 0 1 0 0 0 1 109.85 110 0"/><item objectid="2" transform="1 0 0 0 1 0 0 0 1 109.85 130 0"/></build></model>')
with ZipFile(out,'w',ZIP_DEFLATED) as z:
 z.writestr('[Content_Types].xml','<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
 z.writestr('_rels/.rels','<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
 z.writestr('3D/3dmodel.model',''.join(p))
with ZipFile(out) as z:
 assert z.testzip() is None
 for n in z.namelist():et.fromstring(z.read(n))
 scene=trimesh.load(out)
 print('Loaded 3MF',scene.bounds,len(scene.geometry))
 assert len(scene.geometry)==2 and all(m.is_volume and m.body_count==1 for m in scene.geometry.values())