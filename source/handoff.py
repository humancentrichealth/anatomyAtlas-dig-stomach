# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
"""Freeze the gastric engineering handoff with flat source claims."""
import json
import os
from pathlib import Path
import complete as p

m=p.m
A=p.A
C=p.C


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def pin(path):
    row=A.pin(path)
    if os.name=="nt" and len(row["path"])>=248 and not row["path"].startswith("\\\\?\\"):
        row["path"]="\\\\?\\"+os.path.normpath(row["path"])
    return row


def freeze():
    geometry=read(C/"geometry-qualification.json")
    cap=read(C/"cap-boundary-comparison.json")["targets"]
    targets=read(C/"target-and-plane-qualification.json")
    model=read(C/"model-validation.json")["response"]["result"]
    model=model.get("structuredContent") or json.loads(model["content"][0]["text"])
    assert model["status"]=="pass" and read(C/"verify-native.json")["overall_technical_status"]=="pass"
    assert read(C/"semantic-parity.json")["parity"] and A.sha(p.PRIMARY)==A.sha(p.STRICT)
    assert geometry["nativeWholeTopology"]["topology"]["triangles"]>=6000
    assert len(geometry["nativeRig"]["physicalClosureAnchors"])==7
    assert {v["centroidsInsideNativeContour"] for v in cap.values()}=={8994,408}
    assert {v["genuineLumenTriangles"] for v in targets["targetReviews"].values()}=={8994,408}
    files={"leaf":pin(p.LEAF),"field":pin(p.FIELD),"bundle":pin(p.PRIMARY),
           "structureVault":pin(C/(m.SLUG+".q42")),"elementVault":pin(C/"element.q42")}
    views={key:pin(p.PREVIEW/(source+"-view-assumed.png"))
           for key,source in (("front","front"),("side","side"),("threeQuarter","three-quarter"))}
    A.write_json(C/"native-view-observations.json",{**A.RIGHTS_JSON,"primarySource":files["leaf"],"nativeViews":views,
       "front":"The wide gastric body joins an elevated left fundic dome. The lesser curvature has a sharp angular incisure. The narrowed outlet remains continuous with the antrum and short duodenal transition.",
       "side":"The cardial inlet and pyloric outlet occupy distinct ends of a curved wall. Projection reveals the outer thickness near the pyloric ring.",
       "threeQuarter":"Separate gastric and gastroepiploic arcades follow the lesser and greater curvature envelopes. The fundic dome rises lateral to the cardial insertion.",
       "internalDissection":{"view":pin(C/"supplementary/mucosal-dissection/front-view-assumed.png"),
           "alternate":pin(C/"supplementary/mucosal-dissection/three-quarter-view-assumed.png"),
           "observation":"Longitudinal tissue folds are visible along the continuous mucosal surface, extending from fundic-corporeal territory toward the antrum. The thick pyloric wall narrows the true channel."}})
    evidence=[pin(C/name) for name in ("geometry-qualification.json","cap-boundary-comparison.json","target-and-plane-qualification.json",
       "native-view-observations.json","model-validation.json","parameter-ledger.json","semantic-parity.json","source-register.json",
       "hmc-member-evidence.json","verify-native.json","preview/review-receipt.json")]
    selection=m.HERE/"selection.json"
    row={"job":m.JOB,"assetId":m.ASSET,"producer":m.PRODUCER,"scope":p.SCOPE,"openScope":p.OPEN,"mode":"repaired",
         "packageRoot":str(m.HERE),"files":files,"threeViews":views,"strictHmc":pin(p.STRICT),"reviewEvidence":evidence}
    A.write_json(selection,{**A.RIGHTS_JSON,"licenseUrl":A.LICENSE_IRI,"schema":"qualia.anatomy.wave76.selection/v1","rows":[row]})
    claims={r["path"]:r for r in (*files.values(),*views.values(),*evidence,row["strictHmc"],pin(selection))}
    paths=[Path(__file__),C/"source.vibe",C/"repack.vibe"]
    paths.extend(m.HERE/name for name in ("author.py","semantics.py","geometry_checks.py","motion.py","complete.py","native_cap_audit.py"))
    for root in (p.X,C/"supplementary"):
        paths.extend(path for path in root.rglob("*") if path.is_file())
    for path in paths:
        r=pin(path)
        claims[r["path"]]=r
    doc={**A.RIGHTS_JSON,"licenseUrl":A.LICENSE_IRI,"schema":"qualia.anatomy.producer-handoff/v1","job":m.JOB,
         "assetId":m.ASSET,"producer":m.PRODUCER,"candidateRun":"canonical","geometryAttempt":m.RUN.name,
         "hmc":str(p.PRIMARY),"candidateMember":"outputs/"+p.LEAF.name,"fieldMember":"outputs/"+p.FIELD.name,
         "meshTriangleCount":geometry["nativeWholeTopology"]["topology"]["triangles"],"reopenMatch":True,
         "sections":geometry["sections"],"scope":p.SCOPE,"openScope":p.OPEN,"targetReviews":targets["targetReviews"],
         "planeReviews":targets["planeReviews"],"artifacts":list(claims.values())}
    result=A.write_json(m.HERE/"producer-handoff.json",doc)
    assert result["bytes"]>=2000
    print({"handoff":result,"selection":pin(selection),"bundle":files["bundle"]},flush=True)


if __name__=="__main__":
    freeze()
