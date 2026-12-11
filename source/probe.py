# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
"""Check welded native gastric wall geometry and exact porous contours."""
import sys
from pathlib import Path
import author as m
A=m.a
for name in sys.argv[1:] or ("whole","stomach","lesser_arcade","greater_arcade"):
    path=m.RUN/"geometry"/"export"/(name+".10d")
    topo=A.topology_probe(path)
    results=A.proper_intersections(path)
    print(name,topo["triangles"],len(topo["components"]),topo["negativeComponents"],A.no_edge_faults(topo),results,flush=True)
    if results["properCrossings"]:
        pts,faces,_=A.decoded_points(path)
        for i,j in results["properCrossings"][:8]:
            print(i,j,*[tuple(round(1000*sum(pts[v][k] for v in faces[f])/3,3) for k in range(3)) for f in (i,j)],flush=True)
    if name=="whole":
        surface=A.mesh_surface(path)
        for label,plane,region in m.PLANES:
            c=A.cut_contours(surface,plane,include_tissue=True)
            print(label,c["openVertices"],c["wallAndCavityContourCount"],[x["netLumenAreaMm2"] for x in c["cavities"]],c["netTissueAreaMm2"],flush=True)
