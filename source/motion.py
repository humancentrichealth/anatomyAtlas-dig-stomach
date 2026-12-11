# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
"""Exercise time-ordered gastric displacement on registered lumen sections."""
from math import pi
import author as m

A=m.a
CHANNELS=(("body",7.0,.12,.22),("pyloric-antrum",15.0,.34,.28),("pyloric-sphincter",18.0,.56,.38))


def loft(name,rings,caps=False):
    raw=",".join("["+",".join("["+",".join(p)+"]" for p in ring)+"]" for ring in rings)
    return A.loft_invoke(name,raw,interpolation="linear",samples=2,caps=caps)


def export():
    draft=m.rows()
    bank={}
    for i,(key,station,onset,amplitude) in enumerate(CHANNELS):
        for phase,time in (("rest",onset-.02),("contraction",onset+.05),("recovered",onset+.22)):
            name=f"phase_{i}_{phase}"
            draft.append(f'''let {name}_track=capability.invoke("hypermedia.kinetics.evaluate_nla_channelbag",{{
              strips:[
               {{name:"{key}-contract",start_time:{onset:.4f},end_time:{onset+.10:.4f},weight:1.0,blend_mode:"replace",
                transition:"linear",start_val:[0.0,0.0,0.0],end_val:[{amplitude},0.0,0.0]}},
               {{name:"{key}-recover",start_time:{onset+.10:.4f},end_time:{onset+.20:.4f},weight:1.0,blend_mode:"replace",
                transition:"linear",start_val:[{amplitude},0.0,0.0],end_val:[0.0,0.0,0.0]}}
              ],eval_time:{time:.4f}
            }});''')
            exterior=[]
            interior=[]
            for t,gain in ((station-.5,.45),(station,1),(station+.5,.45)):
                centre=m.xyz(t)
                exterior.append([[A.fmt(v*.001) for v in m.section_point(t,theta,1)] for theta in m.THETA])
                interior.append([[f'({A.fmt(v*.001)}+({A.fmt((c-v)*.001)})*{gain}*{name}_track.evaluated_value[0])'
                                  for c,v in zip(centre,m.section_point(t,theta,0))] for theta in m.THETA])
            draft.append(loft(name+"_outer",exterior))
            draft.append(loft(name+"_inner",[list(reversed(r)) for r in interior]))
            draft.append(loft(name+"_proximal",[interior[0],exterior[0]]))
            draft.append(loft(name+"_distal",[exterior[-1],interior[-1]]))
            draft.extend(A.as_mesh(name,tuple(name+v for v in ("_outer","_inner","_proximal","_distal"))))
            token=name+"_asset"
            draft.append(A.compile_mesh(token,name,m.ASSET+"#"+key+"-"+phase))
            bank[f"actuator-witness/{key}-{phase}.10d"]=token
    return m.w.produce(m.RUN/"native-actuator-final",A.file_bank(draft,bank))


if __name__=="__main__":
    print(export(),flush=True)
