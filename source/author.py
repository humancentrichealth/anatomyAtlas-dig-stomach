# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
"""Original physically registered adult gastric wall and curvature arcades."""
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
import importlib.util
from math import cos,exp,pi,sin,sqrt
import os
from pathlib import Path
import sys

sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
RUN=HERE/os.getenv("W76_P3_NATIVE","native-c")
CANON=HERE/"canonical"
GOLD=Path("C:/github/synth/production/anatomy-wave59/dig-enteric-wall-r2/author.py")
VERIFIED=Path("C:/github/synth/production/anatomy-wave74/lymph-spleen-thymus-thoracic-duct-r2/author.py")


def load(name,path):
    spec=importlib.util.spec_from_file_location(name,path)
    resolved=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(resolved)
    return resolved


q=load("w74_native_pattern",VERIFIED)
w=q.w
w.HERE=HERE
a=q.a
gold=q.gold
ASSET="urn:qualia:anatomy:medical-atlas:digestive:adult-reference:adult-whole-stomach-cardia-fundus-body-pyloric-antrum-sphincter-longitudinal-mucosal-rugae-and-gastric-vascular-arcades-skl2:r3"
SLUG=ASSET.split(":")[-2]
JOB="DIG-STOMACH"
PRODUCER="w76-p3-dig-stomach-rugae-arcades"
CAVITIES=(ASSET+"#gastric-fundic-corporeal-rugal-lumen",ASSET+"#pyloric-antral-canal-sphincteric-lumen")
TISSUE=ASSET+"#gastric-wall"
NEUTRAL=ASSET+"#unassigned-exact-control-interior"
HEADER=q.HEADER
# Stations list centre and lesser, greater, anteroposterior radii in mm.
KNOTS=(
  (-6,103,-1,9.3,10,8.3),(-6,93,-.7,10.4,11,9.4),
  (-5,82,0,13.8,21.4,12.0),(-3,70,2,17.0,39,21.0),
  (0,57,4,20.5,57.6,29.1),(2.5,43,5.5,25.2,60.0,34.0),
  (4.1,28,7.5,28,58.4,36.0),(5.5,13,7.8,28,51.2,34.7),
  (6.0,-1,6.7,26.4,44.7,32.3),(5.1,-15,4.3,24.7,37.5,27.0),
  (.7,-29,2.5,22.2,30.5,23.6),(-7.5,-41,2,19.9,25.7,20.7),
  (-19.3,-49.5,2.5,17.9,21.8,18.4),(-32.0,-53.5,3.1,17.9,18.7,16.1),
  (-46.2,-53.1,3.0,16.2,16.7,14.8),(-59.2,-49.0,2.2,13.1,13.3,12.2),
  (-69.4,-44.6,1.5,10.9,10.8,9.8),(-75.7,-41.6,1.2,9.2,9.6,9.0),
  (-81.1,-39.0,1.0,10.9,10.6,10.4),(-86.4,-36.9,.74,9.5,9.1,8.8),
  (-92.3,-34.8,.39,7.8,7.8,7.5),(-103,-31.2,-.1,9.2,9.1,8.4),
  (-115,-29.8,-1,9.0,9.5,8.7),
)
PYLORUS=18.0
LAYERS=(
  ("inner-oblique-muscular-layer",.29,.46),
  ("middle-circular-muscular-layer",.46,.79),
  ("outer-longitudinal-muscular-layer",.79,.955),
)
N=64
THETA=tuple(2*pi*i/N for i in range(N))
RANGES={"fundic":(2.5,8.5),"pyloric":(15,21),"proximal-transit":(0,6),
        "body-transit":(5,12.5),"antral-transit":(11,17.5),"outlet-transit":(16.5,22)}


def rows():
    return [HEADER.replace("# ","// "),'requires [capability("capability.invoke")];']


def clamp(x,lo=0,hi=1):
    return max(lo,min(hi,x))


def bell(x,centre,width):
    return exp(-((x-centre)/width)**2)


def xyz(t):
    return pose(t)[0]


@lru_cache
def pose(t):
    t=clamp(t,0,len(KNOTS)-1)
    i=min(int(t),len(KNOTS)-2)
    u=t-i
    before=KNOTS[max(i-1,0)]
    first=KNOTS[i]
    second=KNOTS[i+1]
    after=KNOTS[min(i+2,len(KNOTS)-1)]
    values=[]
    slopes=[]
    for a0,a1,a2,a3 in zip(before,first,second,after):
        t0=(a2-a0)/2
        t1=(a3-a1)/2
        values.append((2*u**3-3*u*u+1)*a1+(u**3-2*u*u+u)*t0+(-2*u**3+3*u*u)*a2+(u**3-u*u)*t1)
        slopes.append((6*u*u-6*u)*a1+(3*u*u-4*u+1)*t0+(-6*u*u+6*u)*a2+(3*u*u-2*u)*t1)
    tangent=gold.norm(slopes[:3])
    transverse=gold.norm((-tangent[1],tangent[0],0.0))
    depth=gold.cross(tangent,transverse)
    return tuple(values[:3]),tangent,transverse,depth,tuple(values[3:])


def fold_height(t,theta):
    body=clamp((t-1.4)/1.3)*clamp((16.4-t)/3.4)
    # Ridge axes run longitudinally; proximal amplitude and peripheral branching vary gently.
    main=max(0,cos(12*theta+.55*sin(t*.52)+.2*sin(3*theta+t*.29)))**5
    minor=max(0,cos(16*theta+.8*sin(t*.31-.4)+1.07))**10
    neighbourhood=1+.27*cos(theta+1.6)+.21*sin(t*.81+theta*1.9)
    return body*(3.35*main*neighbourhood+.67*minor)


def tissue_depth(t,d):
    # Circular fibres occupy a larger fraction of the wall near the true ring.
    focus=bell(t,PYLORUS,.72)
    shift={.29:-.044,.46:-.103,.79:.075,.955:.012}
    return clamp(d+focus*shift.get(d,0))


def section_point(t,theta,d):
    c,tangent,u,v,(less,greater,ap)=pose(t)
    st,ct=sin(theta),cos(theta)
    lateral=greater if st>=0 else less
    incisure=6.8*bell(t,11.85,.68)*max(0,-st)**5
    outer_x=lateral-incisure
    base_wall=2.18+1.55*bell(t,6.9,5.2)+.65*bell(t,14.7,2.3)+.86*bell(t,3.25,1.54)
    sph=5.5*bell(t,PYLORUS,.62)
    wall=base_wall+sph
    fraction=tissue_depth(t,d)
    soft=fold_height(t,theta)*max(0,1-fraction/.29)
    wx=outer_x-wall*(1-fraction)-soft
    wz=ap-.89*wall*(1-fraction)-.86*soft
    quat=(wx*st,wz*ct)
    x,y,z=tuple(c[i]+quat[0]*u[i]+quat[1]*v[i] for i in range(3))
    # A single monotone spatial shear gives the outer, muscular, and mucosal
    # walls the same fundic dome without folding one layer through another.
    lateral=clamp((x-7)/37)
    cranial=clamp((y-27)/49)
    bump=33*lateral*lateral*(3-2*lateral)*cranial*cranial*(3-2*cranial)
    return (x,y+bump,z)


def grid(start,end,pitch=.5):
    n=round((end-start)/pitch)
    return tuple(start+(end-start)*i/n for i in range(n+1))


def stomach(draft,name,start,end,lower=0,upper=1):
    loc=grid(start,end)
    exterior=[[section_point(t,theta,upper) for theta in THETA] for t in loc]
    interior=[[section_point(t,theta,lower) for theta in THETA] for t in loc]
    q.tandem_ends(name,(exterior,interior),True,True,False,False,draft)


def vascular_path(which):
    greater=which=="greater"
    points=[]
    for k,t in enumerate(grid(4.5 if greater else 3.0,17.0,1.0)):
        theta=pi/2 if greater else pi*1.5
        path=section_point(t,theta,1)
        _,_,u,_,_=pose(t)
        # A thin omental clearance allows the primary to retain a separate true arterial lumen.
        offset=(6.3 if greater else -7.6)+.6*sin(t*.63)
        z_shift=2.2*sin(t*.38)+(2.4 if greater else 3.1)
        xyz=(path[0]+offset*u[0],path[1]+offset*u[1],path[2]+z_shift)
        r=1.48+(0.21 if greater else .04)+.28*(1+sin((t-4)*.19))/2
        points.append((*xyz,r))
    return q.center_path(points,2)


def arcade(draft,which):
    q.shaped_tube(draft,which+"_arcade",vascular_path(which),24,.68,.88)


def whole(draft):
    stomach(draft,"stomach",0,22)
    arcade(draft,"lesser")
    arcade(draft,"greater")
    draft.extend(a.as_mesh("whole",("stomach","lesser_arcade","greater_arcade")))


def pyloric_plane():
    c,t,_,_,_=pose(PYLORUS)
    return tuple(t)+(-sum(x*y*.001 for x,y in zip(c,t)),)


PLANES=(
    ("coronal-whole-stomach-rugae-pylorus",(0,0,1,-.0027),"whole"),
    ("axial-pyloric-sphincter-antrum",(0,1,0,.0390),"whole"),
    ("sagittal-cardia-fundus-body",(1,0,0,-.0043),"whole"),
    ("axial-fundic-corporeal-rugal-companion",(0,1,0,-.0483),"fundic"),
    ("oblique-transverse-pyloric-ring-companion",pyloric_plane(),"pyloric"),
)


def raw():
    draft=rows()
    whole(draft)
    bank={}
    for name in ("whole","stomach","lesser_arcade","greater_arcade"):
        draft.append(a.compile_mesh(name+"_asset",name,ASSET+"#"+name.replace("_","-")))
        bank[name+".10d"]=name+"_asset"
    for name,lo,hi in LAYERS:
        key=name.replace("-","_")
        stomach(draft,key,2,20,lo,hi)
        draft.append(a.compile_mesh(key+"_asset",key,ASSET+"#"+name))
        bank["layers/"+name+".10d"]=key+"_asset"
    # Native bisect through the intact gastric body shows the genuine inner mucosal relief.
    draft.append(a.cut_vibe("mucosal_dissection","stomach",(0,0,.0027),(0,0,1)))
    draft.append(a.compile_mesh("mucosal_leaf","mucosal_dissection",ASSET+"#coronal-mucosal-visual-dissection"))
    bank["views/coronal-mucosal-visual-dissection.10d"]="mucosal_leaf"
    return w.produce(RUN/"geometry",a.file_bank(draft,bank))


RIG=(
    ("gastric-wall",None,0.0,0.0),("cardia",0,.014,.015),("fundus",1,.030,.040),
    ("body",2,.055,.085),("angular-incisure",3,.024,.016),("pyloric-antrum",4,.065,.033),
    ("pyloric-canal",5,.046,.017),("pyloric-sphincter",6,.072,.010),
    ("duodenal-transition",7,.019,.027),("lesser-curvature-gastric-arterial-arcade",0,0,0),
    ("greater-curvature-gastroepiploic-arterial-arcade",0,0,0),
    ("inner-oblique-muscular-layer",3,.022,.08),("middle-circular-muscular-layer",7,.066,.014),
    ("outer-longitudinal-muscular-layer",3,.039,.10),(CAVITIES[0],2,0.0,.08),(CAVITIES[1],7,0.0,.018),
)


LANDMARKS=(
    ("cardial-serosal-anchor",1,2.0,pi/2,1.0),
    ("fundic-dome-serosal-anchor",2,3.5,pi/2,1.0),
    ("body-serosal-anchor",3,7.0,0,1.0),
    ("angular-incisure-serosal-anchor",4,12.0,pi*1.5,1.0),
    ("antral-serosal-anchor",5,15.0,0,1.0),
    ("pyloric-canal-serosal-anchor",6,17.0,0,1.0),
    ("pyloric-ring-anterior-anchor",7,18.0,0,1.0),
)


def rig():
    units=[]
    for name,parent,limit,length in RIG:
        iri=name if name.startswith("urn:") else ASSET+"#"+name
        link="" if parent is None else f"parent:{parent},"
        units.append(f'{{iri:"{iri}",{link}swing_twist_rad:[{limit},{limit},0,0],solver_regime:0,'
                     f'cortical_bmd_mg_cm3:0,trabecular_bv_tv:0,bone_length_m:{length},segment_mass_kg:0,'
                     'epistemic_tier:6,observation_method:0,confidence_q8:165,flags:0,provenance_assertion_idx:0}')
    constraints=[]
    for name,joint,t,theta,d in LANDMARKS:
        point=[round(v*.001,10) for v in section_point(t,theta,d)]
        constraints.append(f'{{iri:"{ASSET}#{name}",joint_a:0,joint_b:{joint},closure_type:0,'
            f'anchor_a_m:{point},anchor_b_m:{point},stiffness_n_m:9.0,damping_n_s_m:0.32,'
            'rest_angle_rad:0.0,tolerance_m:0.0012,provenance_word:0}')
    return ('let registered=capability.invoke("hypermedia.kinetics.compile_skl2_rig",'
            '{source:sealed.asset,joints:['+",".join(units)+'],loop_closures:['+",".join(constraints)+']});')


def stem(region):
    if region=="whole":
        return SLUG
    if region in ("fundic","pyloric"):
        return CAVITIES[0 if region=="fundic" else 1].split("#")[1]
    return region+"-gastric-registration"


def field(region):
    draft=rows()
    if region=="whole":
        whole(draft)
        mesh="whole"
    else:
        mesh="registered_segment"
        stomach(draft,mesh,*RANGES[region])
    iri=CAVITIES[1 if region in ("pyloric","outlet-transit","antral-transit") else 0]
    if region=="whole":
        iri=NEUTRAL
    draft.append(f'let sealed=capability.invoke("hypermedia.manifold.seal_sdf_brick_10d",'
                 f'{{mesh:{mesh},entity_iri:"{ASSET}",wall_iri:"{TISSUE}",lumen_iri:"{iri}",'
                 f'resolution:{56 if region=="whole" else 48},padding:0.003,narrow_band_voxels:4.0}});')
    asset="sealed.asset"
    if region=="whole":
        draft.append(rig())
        asset="registered.container_10d"
    name=stem(region)
    bank={name+".10d":asset,name+".sdfb":"sealed.field"}
    for i,(key,plane,scope) in enumerate(PLANES):
        if scope==region:
            draft.append(f'let choice_{i}=capability.invoke("hypermedia.manifold.configure_interactive_cutaway",'
                         f'{{source:{asset},plane_abcd:{list(plane)}}});')
            bank["sections/"+key+".json"]=f"choice_{i}.descriptor"
    return w.produce(RUN/("field-"+region),a.file_bank(draft,bank))


if __name__=="__main__":
    if "probe" in sys.argv:
        print(raw(),flush=True)
    if "field" in sys.argv:
        opts=sys.argv[sys.argv.index("field")+1:] or ["whole",*RANGES]
        with ThreadPoolExecutor(max_workers=3) as pool:
            for name in pool.map(field,opts):
                print(name,flush=True)
