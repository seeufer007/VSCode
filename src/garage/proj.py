import sys, ezdxf, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from ezdxf.disassemble import recursive_decompose
doc=ezdxf.readfile(sys.argv[1]); m=doc.modelspace()
segs=[]
def add(pts,closed=False):
    pts=[tuple(p) for p in pts]
    for a,b in zip(pts,pts[1:]+(pts[:1] if closed else [])): segs.append((a,b))
from collections import Counter; cnt=Counter()
for e in recursive_decompose(m):
    t=e.dxftype(); cnt[t]+=1
    if t=='LINE': add([e.dxf.start,e.dxf.end])
    elif t=='POLYLINE':
        if e.is_poly_face_mesh or e.is_polygon_mesh:
            for f in e.faces(): add([v.dxf.location for v in f],True)
        else: add(list(e.points()),e.is_closed)
    elif t=='CIRCLE':
        c=e.dxf.center; r=e.dxf.radius
        add([e.ocs().to_wcs((c[0]+r*np.cos(a),c[1]+r*np.sin(a),c[2])) for a in np.linspace(0,2*np.pi,25)])
print(cnt, len(segs))
S=np.array(segs); np.save("segs.npy",S)
for name,(i,j) in {"top":(0,1),"front":(0,2),"side":(1,2)}.items():
    fig,ax=plt.subplots(figsize=(10,10))
    for a,b in S: ax.plot([a[i],b[i]],[a[j],b[j]],'k-',lw=.3)
    ax.set_aspect('equal'); ax.grid(True,lw=.2); fig.savefig(f"{name}.png",dpi=90); plt.close(fig)
