# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
"""Verify the measured gastric lumen, solid wall, and native kinematic witnesses."""
import json
from math import dist,pi,sin
from struct import unpack_from
import author as m
import motion
import native_cap_audit

A=m.a
C=m.CANON
X=C/"export"
LEAF=X/(m.SLUG+".10d")
FIELD=X/(m.SLUG+".sdfb")
REGIONS=("whole",*m.RANGES)
WINDOWS=("proximal-transit","body-transit","antral-transit","outlet-transit")
ANATOMY=("whole","stomach","lesser_arcade","greater_arcade")


def source(region,suffix=".10d"):
    return X/(m.stem(region)+suffix)


def metre(point):
    return tuple(v*.001 for v in point)


def sample(field,points):
    origin,step,_,_,distance=A.read_field(field)
    return [A.tetra_sample(p,origin,step,distance) for p in points]


def plane_at(t):
    c,axis,_,_,_=m.pose(t)
    return tuple(axis)+(-sum(.001*a*b for a,b in zip(c,axis)),)


def sha_bound_geometry(path):
    topo=A.topology_probe(path)
    crossing=A.proper_intersections(path)
    assert A.no_edge_faults(topo) and not crossing["properCrossings"],(path,crossing)
    return {"source":A.pin(path),"topology":topo,"properCrossings":crossing}


def route(region,points,radius):
    field=source(region,".sdfb")
    signs=sample(field,points)
    assert min(signs)>0,(region,signs,points)
    r=m.w.trace(field,points,radius)
    r.update(nativeSource=A.pin(source(region)),exactGuideSignedM=signs,guideXYZMetres=points)
    return r


def opening(region,t,direction):
    end=metre(m.xyz(t))
    axis=m.pose(t)[1]
    points=[tuple(v+direction*scale*u for v,u in zip(end,axis))
            for scale in (-.0016,-.0008,0,.0008,.0016)]
    return {"acceptedMouthAt":end,"outwardAxis":tuple(direction*v for v in axis),
            "signedCrossing":route(region,points,.0044)}


def entire_route():
    transition_t=[]
    for a,b in zip(WINDOWS,WINDOWS[1:]):
        overlap=(m.RANGES[b][0],m.RANGES[a][1])
        assert overlap[1]>overlap[0]
        t=sum(overlap)/2
        pt=metre(m.xyz(t))
        fields=[source(k,".sdfb") for k in (a,b)]
        signs=[sample(field,[pt])[0] for field in fields]
        assert min(signs)>0
        transition_t.append({"nativeStations":[a,b],"t":t,"meshXYZ":pt,
                             "positiveBothMetres":signs,"fields":[A.pin(f) for f in fields]})
    checked=[]
    for i,region in enumerate(WINDOWS):
        start,end=m.RANGES[region]
        start=transition_t[i-1]["t"] if i else start+.27
        end=transition_t[i]["t"] if i<len(transition_t) else end-.32
        ts=m.grid(start,end,.38)
        xyz=[metre(m.xyz(t)) for t in ts]
        checked.append({"sourceRegion":region,"stationRange":[start,end],"route":route(region,xyz,.006)})
    # Traverse the true crown pocket from the proximal tubular axis toward its blind fundic dome.
    tc=3.5
    root=m.xyz(tc)
    point=m.section_point(tc,pi/2,0)
    dome=[metre(tuple((1-t)*a+t*b for a,b in zip(root,point))) for t in (.07,.18,.31,.46,.60,.73)]
    crown=route("fundic",dome,.0088)
    entrances={"cardialInlet":opening("proximal-transit",0,-1),"duodenalOutlet":opening("outlet-transit",22,1)}
    return {"nativeThroughPath":checked,"identicalSignedOverlap":transition_t,
            "blindDomeToCorpus":crown,"naturalSpecimenMouths":entrances}


def section_receipts():
    exact=A.mesh_surface(LEAF)
    local={}
    cap_reviews={}
    for key,normal,region in m.PLANES:
        title=X/"sections"/(key+".json")
        d=json.loads(title.read_text(encoding="utf-8"))
        leaf=source(region)
        assert d["source_sha256"]==A.sha(leaf) and d["cut_wall_triangles"]>=200,(key,d)
        assert all(abs(a-b)<1e-9 for a,b in zip(d["plane_abcd"],normal))
        projected=A.cut_contours(exact,normal,include_tissue=True)
        if region=="whole":
            assert all(p["iri"]==m.NEUTRAL for p in d["pick_groups"] if p["surface_region"]==2)
            contours=projected
            named=None
            difference=None
            inside=None
        else:
            named=m.CAVITIES[0 if region=="fundic" else 1]
            contours=A.cut_contours(A.mesh_surface(leaf),normal,include_tissue=True)
            assert not contours["openVertices"] and len(contours["cavities"])==1,(key,contours)
            area=contours["cavities"][0]["netLumenAreaMm2"]
            difference=min(abs(a["netLumenAreaMm2"]-area) for a in projected["cavities"])
            assert difference<.42,(key,area,difference)
            count=sum(p["index_count"]//3 for p in d["pick_groups"] if p["surface_region"]==2 and p["iri"]==named)
            assert count==d["lumen_triangles"] and count>=350,(key,count,d["lumen_triangles"])
            field=source(region,".sdfb")
            cap=native_cap_audit.exact_centroid_filter(field,leaf,normal)
            inside=cap["centroidsInsideNativeContour"]
            assert cap["rawRendererTriangles"]==count and inside>=350 and cap["offTargetComponents"]==0,(key,cap)
            cap_reviews[named]={**cap,"nativeField":A.pin(field),"nativeLeaf":A.pin(leaf),
                                "descriptor":A.pin(title),"planeAbcd":normal}
        local[key]={"member":"outputs/sections/"+key+".json","sourceMember":"outputs/"+leaf.name,
                    "sourceSha256":A.sha(leaf),"descriptor":A.pin(title),"nativeSource":A.pin(leaf),"plane_abcd":normal,
                    "physicalNativeSection":contours,"wholeMeshSection":projected,"nativeContourAreaDifferenceMm2":difference,
                    "wall_triangles":d["cut_wall_triangles"],"lumen_triangles":d["lumen_triangles"],
                    "qualifiedIri":named,"genuineLumenTriangles":inside,"pickGroups":d["pick_groups"]}
    A.write_json(C/"cap-boundary-comparison.json",{**A.RIGHTS_JSON,
        "method":"Renderer-aligned signed tetrahedra clipped to the given plane. Enumerate each bounded cap triangulation and test the triangle centroids against the exact native triangle-mesh contour in the current plane.",
        "sourceCode":A.pin(m.HERE/"native_cap_audit.py"),"targets":cap_reviews})
    return local,cap_reviews


def wall_coats():
    layers={}
    for name,low,high in m.LAYERS:
        path=X/"layers"/(name+".10d")
        topology=A.topology_probe(path)
        assert A.no_edge_faults(topology) and len(topology["components"])==1,(name,topology)
        points,_,_=A.decoded_points(path)
        loci={}
        for tag,t in (("body",7.),("antrum",15.),("pyloricRing",18.)):
            a=m.section_point(t,0,low)
            b=m.section_point(t,0,high)
            ea=min(dist(metre(a),item) for item in points)
            eb=min(dist(metre(b),item) for item in points)
            assert max(ea,eb)<.000014,(name,tag,ea,eb)
            loci[tag]={"anteriorThicknessMm":dist(a,b),"innerSurfaceMetres":metre(a),"outerSurfaceMetres":metre(b),
                       "maxNativeVertexRegistrationM":max(ea,eb),"depthMin":m.tissue_depth(t,low),"depthMax":m.tissue_depth(t,high)}
        layers[name]={"source":A.pin(path),"nativeTriangles":topology["triangles"],"anteriorCoatPositions":loci}
    circular=layers["middle-circular-muscular-layer"]["anteriorCoatPositions"]
    assert circular["pyloricRing"]["anteriorThicknessMm"]>2.5*circular["body"]["anteriorThicknessMm"]
    assert circular["pyloricRing"]["anteriorThicknessMm"]>2.5*circular["antrum"]["anteriorThicknessMm"]
    return layers


def surfaces():
    leaf=X/"organs/stomach.10d"
    points,_,_=A.decoded_points(leaf)
    measured=[]
    for t in (4.,5.,6.,7.,8.,9.,10.,11.,12.):
        section=[]
        for theta in m.THETA[:16]:
            physical=metre(m.section_point(t,theta,0))
            nearest=min(dist(physical,p) for p in points)
            assert nearest<.000015,(physical,nearest)
            section.append({"angleRad":theta,"foldHeightMm":m.fold_height(t,theta),"registeredSurfaceDistanceM":nearest})
        measured.append({"station":t,"innerFoldSamples":section})
    assert max(r["foldHeightMm"] for row in measured for r in row["innerFoldSamples"])>3.0
    arcades={}
    for role in ("lesser","greater"):
        file=X/"organs"/(role+"_arcade.10d")
        path=m.vascular_path(role)
        i=len(path)//2
        c=path[i][:3]
        v=m.gold.norm(m.gold.sub(path[i+1][:3],path[i-1][:3]))
        plane=tuple(v)+(-sum(a*b*.001 for a,b in zip(v,c)),)
        native=A.cut_contours(A.mesh_surface(file),plane,include_tissue=True)
        assert not native["openVertices"] and len(native["cavities"])==1,(role,native)
        arcades[role]={"source":A.pin(file),"nativeBloodContour":native,"transversePlane":plane,
                       "curvatureCentrePathM":[metre(p[:3]) for p in path],
                       "anatomicalAxisPointM":metre(c),
                       "nearestGastricMeshVertexMm":1000*min(dist(metre(c),p) for p in points)}
    return {"foldWitness":measured,"registeredArcades":arcades}


def fnv(text):
    value=0xcbf29ce484222325
    for byte in text.encode("utf-8"):value=((value^byte)*0x100000001b3)&0xffffffffffffffff
    return value&0xfffffffffffffff


def native_rig():
    n=A.section_bytes(LEAF,16)
    lex=A.section_bytes(LEAF,8)
    num,closures=unpack_from("<HH",n,8)
    assert n[:4]==b"SKL2" and num==len(m.RIG) and closures==len(m.LANDMARKS)
    joints=[]
    for i,(name,parent,limit,length) in enumerate(m.RIG):
        iri=name if name.startswith("urn:") else m.ASSET+"#"+name
        at=32+64*i
        joint_id,actual_parent=unpack_from("<QH",n,at)
        native_limits=unpack_from("<4f",n,at+16)
        assert joint_id==fnv(iri) and iri.encode("utf-8") in lex and actual_parent==(65535 if parent is None else parent)
        assert abs(native_limits[0]-limit)<1e-6
        joints.append({"jointIndex":i,"iri":iri,"parentIndex":parent,"nativeSwingTwistRad":native_limits,
                       "segmentExtentMetres":unpack_from("<f",n,at+40)[0]})
    p,_,_=A.decoded_points(LEAF)
    anchors=[]
    for i,(name,slot,t,theta,d) in enumerate(m.LANDMARKS):
        at=32+64*(num+i)
        iri=m.ASSET+"#"+name
        uid,ja,jb=unpack_from("<QHH",n,at)
        a,b=unpack_from("<3f",n,at+16),unpack_from("<3f",n,at+28)
        assert uid==fnv(iri) and ja==0 and jb==slot and a==b and iri.encode("utf-8") in lex
        pos=metre(m.section_point(t,theta,d))
        nearest=min(dist(a,vertex) for vertex in p)
        assert dist(pos,a)<1e-8 and nearest<.000013
        anchors.append({"closureIri":iri,"anchorA":a,"anchorB":b,"registeredJointIri":joints[slot]["iri"],
                        "distanceToNativeWallVertexM":nearest})
    actuators=[]
    for role,t,time,amplitude in motion.CHANNELS:
        plane=plane_at(t)
        result={}
        for phase in ("rest","contraction","recovered"):
            path=X/"actuator-witness"/f"{role}-{phase}.10d"
            cut=A.cut_contours(A.mesh_surface(path),plane,include_tissue=True)
            assert not cut["openVertices"] and len(cut["cavities"])==1,(role,phase,cut)
            result[phase]={"source":A.pin(path),"areaMm2":cut["cavities"][0]["netLumenAreaMm2"],"cut":cut}
        base,active,end=(result[key]["areaMm2"] for key in ("rest","contraction","recovered"))
        assert abs(base-end)<.005 and .60<active/base<.9
        actuators.append({"jointIri":m.ASSET+"#"+role,"onsetSeconds":time,"areaContractionRatio":active/base,
                          "nativeMotionSection":plane,"samples":result})
    return {"physicalJoints":joints,"physicalClosureAnchors":anchors,"motionActuation":actuators,
            "scope":"Native time-ordered radial displacement on registered body, antral and pyloric sections. Actuator geometry is a teaching example without calibrated pressure-flow physiology."}


def verify():
    identity=A.identity_from_10d(LEAF)
    assert all(identity["has_"+t] for t in ("holo","cbld","skl2","sdfb"))
    for region in REGIONS:assert A.section_bytes(source(region),24)==source(region,".sdfb").read_bytes()
    topology=sha_bound_geometry(LEAF)
    assert topology["topology"]["triangles"]>=6000 and len(topology["topology"]["components"])==3
    exact,boundaries=section_receipts()
    proximal=route("fundic",[metre(m.xyz(t)) for t in (3.2,3.7,4.4,5.1)],.009)
    actuators=native_rig()
    coats=wall_coats()
    spatial=surfaces()
    signed=entire_route()
    pylorian=A.cut_contours(A.mesh_surface(LEAF),plane_at(18),include_tissue=True)
    comparison=[]
    for t in (15.,17.,18.,19.,20.5):
        cut=A.cut_contours(A.mesh_surface(X/"organs/stomach.10d"),plane_at(t),include_tissue=True)
        larger=max(a["netLumenAreaMm2"] for a in cut["cavities"])
        comparison.append({"station":t,"areaMm2":larger,"plane":plane_at(t)})
    assert comparison[2]["areaMm2"]<.42*min(comparison[0]["areaMm2"],comparison[-1]["areaMm2"])
    payload={**A.RIGHTS_JSON,"nativeIdentity":identity,"nativeWholeTopology":topology,"sections":list(exact.values()),
             "throughLumenProof":signed,"fundicCentreline":proximal,"mucosaAndArcades":spatial,
             "muscularLayerThickness":coats,"pyloricNarrowingComparison":comparison,"nativeRig":actuators}
    A.write_json(C/"geometry-qualification.json",payload)
    evidence=A.pin(C/"geometry-qualification.json")
    exact_names=[name for name,_,k in m.PLANES if k=="whole"]
    reasons=(
        "Axis-aligned coronal whole-organ control retains mixed gastric wall and contextual vascular sections.",
        "Axis-aligned level of pylorus and antrum intersects several distinct regions. Their raw renderer picks are neutral.",
        "Axis-aligned sagittal through the cardial and fundic-corporeal continuity retains the natural open contour.",
    )
    targets={}
    for row in exact.values():
        iri=row["qualifiedIri"]
        if iri:
            boundary=boundaries[iri]
            comparison=A.pin(C/"cap-boundary-comparison.json")
            targets[iri]={"member":row["member"],"sourceSha256":row["sourceSha256"],"mode":"enclosed",
                          "genuineLumenTriangles":row["genuineLumenTriangles"],
                          "excludedBoundaryTriangles":boundary["excludedBoundaryTriangles"],
                          "offTargetComponents":boundary["offTargetComponents"],
                          "boundaryComparison":comparison,
                          "artifacts":[evidence,comparison,row["descriptor"],row["nativeSource"]] }
    A.write_json(C/"target-and-plane-qualification.json",{**A.RIGHTS_JSON,"targetReviews":targets,
       "planeReviews":{n:{"member":exact[n]["member"],"reason":reason} for n,reason in zip(exact_names,reasons)}})


if __name__=="__main__":
    verify()
