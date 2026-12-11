# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
"""Seal the gastric partonomy, section intent, tissue strata and native rig landmarks."""
import json
import author as m

A=m.a
C=m.CANON
NS=A.NS
FMA="http://purl.org/sig/ont/fma/fma"
UBO="http://purl.obolibrary.org/obo/UBERON_"
FV="C:/github/ontology/biomedical/FMA/fma.q42"
UV="C:/github/ontology/biomedical/uberon/uberon.q42"
TERMS=(
    ("fundus",FMA+"14559","fundus of stomach",FV),("body",FMA+"14560","body of stomach",FV),
    ("cardia",FMA+"14561","cardia of stomach",FV),("lesser-curvature",FMA+"14572","lesser curvature of stomach",FV),
    ("greater-curvature",FMA+"14574","greater curvature of stomach",FV),("pyloric-antrum",FMA+"14579","pyloric antrum",FV),
    ("pyloric-canal",FMA+"14580","pyloric canal",FV),("pyloric-sphincter",FMA+"14916","pyloric sphincter",FV),
    ("left-gastric-contribution",FMA+"14768","left gastric artery",FV),
    ("right-gastric-contribution",FMA+"14776","right gastric artery",FV),
    ("gastric-wall",UBO+"0000945","stomach",UV),
)
LITERATURE=(
    ("https://pmc.ncbi.nlm.nih.gov/articles/PMC8505543/","Human surgical microscopy, histology and micro-CT of the pyloric muscle strata"),
    ("https://onlinelibrary.wiley.com/doi/abs/10.1002/ca.23427","Human muscular architecture of the abdominal oesophagus and stomach"),
    ("https://pmc.ncbi.nlm.nih.gov/articles/PMC10968203/","Human gastric regional wall specimens and rugal morphology"),
    ("https://anatomy.ttuhscep.edu/schemes/celiac.html","Cadaveric dissection landmarks for stomach and named gastric arterial branches"),
)
SCOPE="Original adult stomach teaching chart with continuous cardial inlet, fundic dome, body, lesser angular incisure, antrum, canal and muscular pyloric ring. Sculpted continuous mucosal rugae, separately registered inner oblique, middle circular and outer longitudinal bands, and lesser gastric and greater gastroepiploic arterial arcades."
OPEN="Synthetic distension and muscle thickness assumptions. The two named selections are regional sections of one physically continuous gastric lumen. The separately visualized wall coats are registered analytical leaves. Pyloric contraction and mixing channels are geometric actuation examples. Donor fitting, true pressure, flow, secretion, full vascular branches and clinical qualification remain open."
PREFIX=f"""@prefix a: <{NS}> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix dct: <http://purl.org/dc/terms/> .
@prefix sh: <http://www.w3.org/ns/shacl#> .
"""


def query(vault,expression):
    output=m.w.native(C,["sparql","--vault",vault,"--query",expression,"--format","json","--limit",1000])
    return json.loads(output.stdout)["bindings"]


def graph():
    root=m.ASSET
    rights=f'<{root}> dct:rights "{A.RIGHTS}" ; dct:license <{A.LICENSE_IRI}> .\n'
    entities=("cardia","fundus","body","angular-incisure","pyloric-antrum","pyloric-canal",
              "pyloric-sphincter","duodenal-transition","greater-curvature","lesser-curvature")
    facts=[
        f'<{root}> a a:HumanAnatomy ; rdfs:label "Adult whole stomach, muscular strata and curvature arcades" .',
        f'<{m.TISSUE}> a a:ContinuousOrganWall ; a:partOf <{root}> .',
        f'<{root}#gastric-mucosal-rugae> a a:NativeTissueRelief ; a:partOf <{m.TISSUE}> ; a:ridgeOrientation "longitudinal with varying peripheral ridges" .',
        f'<{root}#lesser-curvature-magenstrasse> a a:MucosalLandmark ; a:partOf <{root}#lesser-curvature> .',
        f'<{root}#angular-incisure> a:occursOn <{root}#lesser-curvature> .',
        f'<{root}#left-gastric-contribution> a:partOf <{root}#lesser-curvature-gastric-arterial-arcade> .',
        f'<{root}#right-gastric-contribution> a:partOf <{root}#lesser-curvature-gastric-arterial-arcade> .',
        f'<{root}#lesser-curvature-gastric-arterial-arcade> a a:ArterialArcade ; a:followsCurvature <{root}#lesser-curvature> .',
        f'<{root}#greater-curvature-gastroepiploic-arterial-arcade> a a:ArterialArcade ; a:followsCurvature <{root}#greater-curvature> .',
        f'<{root}#left-gastroepiploic-contribution> a:partOf <{root}#greater-curvature-gastroepiploic-arterial-arcade> .',
        f'<{root}#right-gastroepiploic-contribution> a:partOf <{root}#greater-curvature-gastroepiploic-arterial-arcade> .',
        f'<{root}#pyloric-sphincter> a:muscularReinforcement <{root}#middle-circular-muscular-layer> .',
        f'<{m.CAVITIES[0]}> a:continuesInto <{m.CAVITIES[1]}> .',
        f'<{m.NEUTRAL}> a a:UnassignedExactControlPick .',
    ]
    facts.extend(f'<{root}#{part}> a a:GastricRegion ; a:partOf <{m.TISSUE}> .' for part in entities)
    for i,iri in enumerate(m.CAVITIES):
        label=("continuous proximal stomach contents space","continuous distal pyloric contents space")[i]
        part=("body","pyloric-canal")[i]
        facts.append(f'<{iri}> a a:AnatomicalCavity ; a:partOf <{m.TISSUE}> ; a:registeredIn <{root}#{part}> ; a:compartmentIdentity "{label}" .')
    for layer,lo,hi in m.LAYERS:
        facts.append(f'<{root}#{layer}> a a:MuscularStratum ; a:partOf <{m.TISSUE}> ; a:dMin {lo} ; a:dMax {hi} ; a:materialRegistration "registered radial wall layer from mucosal to serosal depth" .')
    for part,iri,_,vault in TERMS:
        predicate="fmaReference" if vault==FV else "uberonReference"
        facts.append(f'<{root}#{part}> a:{predicate} <{iri}> .')
    for anchor,slot,t,theta,d in m.LANDMARKS:
        xyz=",".join(A.fmt(v*.001) for v in m.section_point(t,theta,d))
        topic=m.RIG[slot][0]
        facts.append(f'<{root}#{anchor}> a a:MeasuredGastricWallAnchor ; a:anchorFor <{root}#{topic}> ; a:meshCoordinateMetres "{xyz}" .')
    for key,plane,kind in m.PLANES:
        selected=kind in ("fundic","pyloric")
        text=f'<{root}#section-{key}> a a:{"NamedLumenSection" if selected else "MorphologySection"} ; a:sectionKey "{key}" ; a:plane "{",".join(A.fmt(v) for v in plane)}"'
        if selected:text+=f' ; a:sectionLumen <{m.CAVITIES[0 if kind=="fundic" else 1]}>'
        facts.append(text+" .")
    facts.extend(f'<{root}> dct:references <{u}> .' for u,_ in LITERATURE)
    return rights, "\n".join(facts)+"\n"


def prepare():
    C.mkdir(parents=True,exist_ok=True)
    ontology=[]
    for part,iri,label,vault in TERMS:
        values=query(vault,f"SELECT ?label WHERE {{ <{iri}> <http://www.w3.org/2000/01/rdf-schema#label> ?label }}")
        assert any(r["?label"].removesuffix("@en").strip('"').lower()==label for r in values),(iri,values)
        ontology.append({"part":part,"iri":iri,"label":label,"vault":A.pin(vault),"bindings":values})
    rights,facts=graph()
    shape=PREFIX+"""a:CavityShape a sh:NodeShape ; sh:targetClass a:AnatomicalCavity ; sh:property a:Wall, a:Identity .
a:Wall sh:path a:partOf ; sh:minCount 1 ; sh:maxCount 1 ; sh:nodeKind sh:IRI .
a:Identity sh:path a:compartmentIdentity ; sh:minCount 1 ; sh:maxCount 1 .
a:LumenCutShape a sh:NodeShape ; sh:targetClass a:NamedLumenSection ; sh:property a:OneLumen .
a:OneLumen sh:path a:sectionLumen ; sh:minCount 1 ; sh:maxCount 1 .
a:WallDepthShape a sh:NodeShape ; sh:targetClass a:MuscularStratum ; sh:property a:MinDepth, a:MaxDepth .
a:MinDepth sh:path a:dMin ; sh:minCount 1 ; sh:maxCount 1 .
a:MaxDepth sh:path a:dMax ; sh:minCount 1 ; sh:maxCount 1 .
a:RigAnchorShape a sh:NodeShape ; sh:targetClass a:MeasuredGastricWallAnchor ; sh:property a:Coordinate .
a:Coordinate sh:path a:meshCoordinateMetres ; sh:minCount 1 ; sh:maxCount 1 .
"""
    manifest=f"""schema: yaml-ld-q42/v2
id: "{m.ASSET}"
copyright: "{A.RIGHTS}"
license: "{A.LICENSE}"
license_iri: "{A.LICENSE_IRI}"
units: metre
geometry:
  primary: export/{m.SLUG}.10d
  field: export/{m.SLUG}.sdfb
  resolution: [56, 48]
  field_padding_m: 0.003
  narrow_band_voxels: 4
multiscale_strata_l0_l6:
  L0: physical wall and sampled lumen continuity
  L1: SKL2 mixing, pyloric and continuity-anchor data
  L2: registered three-layer wall model and dynamic radial exercise witnesses
  L3: Outside teaching scope
  L4: gross mucosal fold morphology
  L5: Outside teaching scope
  L6QuantumPhysics: Outside teaching scope
"""
    docs={"element.n3":PREFIX+rights+facts,"element.shacl.ttl":shape,"manifest.q42.yaml":manifest,
          "element.shex":f"PREFIX a: <{NS}>\n<AnatomicalCavity> {{ a:partOf IRI ; a:compartmentIdentity . }}\n<MeasuredGastricWallAnchor> {{ a:anchorFor IRI ; a:meshCoordinateMetres . }}\n",
          "partonomy-rules.n3":PREFIX+"{ ?p a:partOf ?s . ?s a:partOf ?r . } => { ?p a:regionalPartOf ?r . } .\n",
          "rights/authorship.n3":PREFIX+rights,
          "species.md":"# Adult stomach, muscular layers, and curvature arcades\n\n"+SCOPE+"\n\n"+OPEN+"\n\n"+
          "\n".join(f"- [{label}]({url})" for url,label in LITERATURE)+"\n"}
    for key,value in docs.items():
        A.write_text(C/key,A.HEADER+value)
    A.write_json(C/"source-register.json",{**A.RIGHTS_JSON,"ontology":ontology,"literature":[{"url":u,"label":v} for u,v in LITERATURE],
       "goldenTemplate":A.pin(m.GOLD),"scopePattern":A.pin(m.VERIFIED),"synth":A.pin(A.SYNTH)})
    result=[]
    for stem in ("element",m.SLUG):
        path=C/(stem+".q42")
        if not path.exists():
            m.w.native(C,["compile","--source",C/"element.n3","--out",path,"--format","n3"],C/(stem+"-compile.log"))
        cavities=query(path,f"SELECT ?s ?role WHERE {{ ?s <{NS}compartmentIdentity> ?role }}")
        layers=query(path,f"SELECT ?s ?lower ?upper WHERE {{ ?s <{NS}dMin> ?lower . ?s <{NS}dMax> ?upper }}")
        anchors=query(path,f"SELECT ?s ?xyz WHERE {{ ?s <{NS}meshCoordinateMetres> ?xyz }}")
        assert {r["?s"].strip("<>") for r in cavities}==set(m.CAVITIES)
        assert len(layers)==3 and len(anchors)==7
        result.append({"vault":A.pin(path),"registeredCavities":cavities,"radialLayers":layers,"physicalAnchors":anchors,
                       "allStatements":query(path,"SELECT ?s ?p ?o WHERE { ?s ?p ?o }")})
    assert result[0]["allStatements"]==result[1]["allStatements"]
    A.write_json(C/"semantic-parity.json",{**A.RIGHTS_JSON,"parity":True,"vaults":result})


if __name__=="__main__":
    prepare()
