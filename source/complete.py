# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
"""Seal canonical gastric wall, layered exhibits, kinematic witnesses and native audit."""
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor
from struct import unpack_from
import author as m
import geometry_checks as g
import semantics as s

A=m.a
C=m.CANON
X=g.X
LEAF=g.LEAF
FIELD=g.FIELD
PRIMARY=C/(m.SLUG+".hmc")
STRICT=C/"strict"/PRIMARY.name
PREVIEW=C/"preview"
SCOPE=s.SCOPE
OPEN=s.OPEN
ORGANS=("stomach","lesser_arcade","greater_arcade")


def run(args,log=None):
    return m.w.native(C,args,log)


def pack():
    bank={}
    for name in g.REGIONS:
        root=m.RUN/("field-"+name)
        for file in sorted((root/"export").rglob("*")):
            if file.is_file():
                key=file.relative_to(root/"export").as_posix()
                assert key not in bank
                bank[key]=file
        bank["authoring/"+name+".vibe"]=root/"source.vibe"
    for name in ORGANS:
        bank["organs/"+name+".10d"]=m.RUN/"geometry"/"export"/(name+".10d")
    gallery=m.RUN/"geometry/export"
    for key in ("layers","views"):
        for file in sorted((gallery/key).glob("*.10d")):
            bank[key+"/"+file.name]=file
    moving=m.RUN/"native-actuator-final"
    for file in sorted((moving/"export"/"actuator-witness").glob("*.10d")):
        bank["actuator-witness/"+file.name]=file
    assert sum(k.startswith("actuator-witness/") for k in bank)==9
    bank["authoring/propulsion-actuators.vibe"]=moving/"source.vibe"
    bank["authoring/gross-reference.vibe"]=m.RUN/"geometry"/"source.vibe"
    for key in ("element.n3","element.q42",m.SLUG+".q42","element.shacl.ttl","element.shex",
                "partonomy-rules.n3","rights/authorship.n3","manifest.q42.yaml","species.md",
                "source-register.json","semantic-parity.json"):
        bank[key]=C/key
    for key in ("author.py","semantics.py","complete.py","geometry_checks.py","motion.py","native_cap_audit.py"):
        bank["authoring/"+key]=m.HERE/key
    inputs=[]
    files=[]
    for i,(key,path) in enumerate(bank.items()):
        kind=path.suffix[1:]
        kind="text" if kind in ("shex","md","py") else kind
        inputs.extend(["--input",f"source-{i}",kind,path])
        files.append(f'{{key:"{key}",kind:"{kind}",input:"source-{i}"}}')
    A.write_text(C/"repack.vibe",A.HEADER.replace("# ","// ")+"let mut asset={files:[\n"+",\n".join(files)+"\n]};\n")
    A.write_text(C/"source.vibe",(m.RUN/"field-whole/source.vibe").read_text(encoding="utf-8"))
    if not PRIMARY.exists():
        run(["produce","--profile","files","--quality-profile","production16","--source",C/"repack.vibe",
             "--out",PRIMARY,"--export-dir",X,*inputs],C/"produce.log")
    A.write_json(C/"hmc-member-evidence.json",{**A.RIGHTS_JSON,"members":A.verify_hmc_members(PRIMARY,X,bank)})


def model():
    _,_,lo,hi=A.mesh_sections(LEAF)
    fields={"height_or_length_m":(hi[1]-lo[1],"Derived"),"body_mass_kg":(None,"Unknown"),
            "cortical_bmd_g_cm3":(None,"Unknown"),
            "kinematic_solver_regime":("Illustrative time-ordered gastric mixing and pyloric constriction","ModelAssumption"),
            "joint_swing_twist_limits":([.072,.072,0,0],"ModelAssumption"),
            "musculotendon_actuation_pathways":(None,"Unknown"),
            "multiscale_strata_l0_l6":(["L0","L1","L2","L3","L4","L5","L6QuantumPhysics"],"Derived")}
    parameter=[{"name":k,"value":v,"claim_basis":b} for k,(v,b) in fields.items()]
    parameter.append({"name":"histological_boundary_description","value":"Physical gastric mucosal relief, three registered muscular strata and contextual arterial lumina",
                      "claim_basis":"Described","references":[{"source_id":u,"kind":"bookmark_iri","observation_method":"Human gross anatomical source"} for u,_ in s.LITERATURE]})
    loci=[]
    for i,kind in enumerate(("fundic","pyloric")):
        path=g.source(kind)
        data=path.read_bytes()
        table,count=unpack_from("<II",data,56)
        offset=next(unpack_from("<I",data,table+24*i+4)[0] for i in range(count) if data[table+24*i]==24)
        loci.append({"node_id":m.CAVITIES[i],"shape":"AnatomicalCavity","did":m.CAVITIES[i],
                    "ontology_ref":s.FMA+("14559" if i==0 else "14581"),"stream_state":"LoadedHmcPayload",
                    "sdf_buffer_offset":offset,"ten_d_vector_ref":"outputs/"+path.name})
    args={"subject_class":"HumanAnatomy","asset_10d_path":str(LEAF),"fields":parameter,"shex_nodes":loci,
          "data_ttl":(C/"element.n3").read_text(encoding="utf-8"),"shapes_ttl":(C/"element.shacl.ttl").read_text(encoding="utf-8")}
    calls=[{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},
           "clientInfo":{"name":m.PRODUCER,"version":"1"}}},{"jsonrpc":"2.0","method":"notifications/initialized"},
           {"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"synth_validate_model","arguments":args}}]
    proc=A.subprocess.run([str(A.SYNTH),"mcp"],cwd=m.HERE,
        env=dict(os.environ,SYNTH_INPUT_ROOT="C:/github",SYNTH_OUTPUT_ROOT=str(m.HERE)),
        input="\n".join(map(json.dumps,calls))+"\n",capture_output=True,encoding="utf-8",check=True,timeout=260)
    raw=next(j for line in proc.stdout.splitlines() if line.startswith("{") and (j:=json.loads(line)).get("id")==2)
    result=raw["result"]
    verdict=result.get("structuredContent") or json.loads(result["content"][0]["text"])
    A.write_json(C/"model-validation.json",{**A.RIGHTS_JSON,"response":raw})
    A.write_json(C/"parameter-ledger.json",{**A.RIGHTS_JSON,"fields":parameter,"shexNodes":loci})
    assert verdict["status"]=="pass",verdict


def previews():
    if not PREVIEW.exists():
        run(["preview","--asset",LEAF,"--out",PREVIEW,"--hmc",PRIMARY,"--asset-key","outputs/"+LEAF.name],C/"preview.log")
    (C/"supplementary").mkdir(exist_ok=True)
    panels={"mucosal-dissection":X/"views/coronal-mucosal-visual-dissection.10d",
            "fundic-registration":g.source("fundic"),"pyloric-registration":g.source("pyloric"),
            "circular-coat":X/"layers/middle-circular-muscular-layer.10d"}
    for name,leaf in panels.items():
        out=C/"supplementary"/name
        if not out.exists():
            run(["preview","--asset",leaf,"--out",out],C/"supplementary"/(name+".log"))


def strict():
    STRICT.parent.mkdir(exist_ok=True)
    if not STRICT.exists():
        run(["produce","--reopen",PRIMARY,"--out",STRICT,"--export-dir",STRICT.parent/"export"],C/"reopen.log")
    assert A.sha(STRICT)==A.sha(PRIMARY)


def verify():
    result=json.loads(run(["verify-outputs",X]).stdout)
    assert result["overall_technical_status"]=="pass",result
    A.write_json(C/"verify-native.json",{**A.RIGHTS_JSON,**result})


def checks():
    with ThreadPoolExecutor(max_workers=5) as pool:
        for future in [pool.submit(job) for job in (previews,strict,verify,model,g.verify)]:
            future.result()


if __name__=="__main__":
    if "pack" in sys.argv: pack()
    if "checks" in sys.argv: checks()
