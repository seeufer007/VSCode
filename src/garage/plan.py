import sys, numpy as np, ezdxf
from ezdxf.enums import TextEntityAlignment
S=np.load("clean.npy")
S=S-np.array([2392.7775,1723.9548,0])
# Person (MARC) ausblenden
mx=(S[:,:,0]>330)&(S[:,:,0]<780)&(S[:,:,1]<345)&(S[:,:,2]>-120)
S=S[~mx.all(axis=1)]
doc=ezdxf.new("R2010",setup=True); doc.units=ezdxf.units.MM
for n,c in [("KONTUR",7),("BEMASSUNG",1),("TEXT",3),("RAHMEN",8)]: doc.layers.add(n,color=c)
msp=doc.modelspace()
ds=doc.dimstyles.duplicate_entry("EZDXF","GAR"); ds.dxf.dimtxt=120; ds.dxf.dimasz=90; ds.dxf.dimexe=60; ds.dxf.dimexo=40; ds.dxf.dimdec=0; ds.dxf.dimclrt=1; ds.dxf.dimlfac=1; ds.dxf.dimpost=""
def view(sel,i,j,ox,oy,flip=False):
    P=S[sel] if sel is not None else S
    a=P[:,:,[i,j]].copy()
    if flip: a[:,:,0]*=-1
    d=a[:,0]-a[:,1]; ax=(np.abs(d)<0.5).any(axis=1)  # nur achsparallele Kanten
    a=np.round(a[ax])
    seen=set()
    for p,q in a:
        k=tuple(sorted([tuple(p),tuple(q)]))
        if k in seen or k[0]==k[1]: continue
        seen.add(k); msp.add_line((p[0]+ox,p[1]+oy),(q[0]+ox,q[1]+oy),dxfattribs={"layer":"KONTUR"})
def dim(p1,p2,base,ang=0,ox=0,oy=0):
    msp.add_linear_dim(base=(base[0]+ox,base[1]+oy),p1=(p1[0]+ox,p1[1]+oy),p2=(p2[0]+ox,p2[1]+oy),angle=ang,dimstyle="GAR",dxfattribs={"layer":"BEMASSUNG"}).render()
def txt(t,x,y,h=180):
    msp.add_text(t,height=h,dxfattribs={"layer":"TEXT"}).set_placement((x,y),align=TextEntityAlignment.MIDDLE_CENTER)
# 1 Grundriss (Schnitt bei z=1000: alles unterhalb)
zmax=S[:,:,2].max(axis=1); g=(zmax<=1000)&(S[:,:,2].min(axis=1)>-130)
view(g,0,1,0,0)
txt("GRUNDRISS (SCHNITT +1.00)",2775,-1500,220)
dim((0,0),(5550,0),(0,-500)); dim((0,0),(0,6000),(-600,0),90)
dim((0,55),(200,55),(0,-900)); dim((200,55),(2604,55),(0,-900)); dim((2604,55),(2804,55),(0,-900)); dim((2804,55),(5294,55),(0,-900)); dim((5294,55),(5494,55),(0,-900))
dim((5494,55),(5494,255),(6000,0),90); dim((5494,255),(5494,2897),(6000,0),90); dim((5494,2897),(5494,3103),(6000,0),90); dim((5494,3103),(5494,5745),(6000,0),90); dim((5494,5745),(5494,5945),(6000,0),90)
txt("WESTSEITE OFFEN",2775,3000,150)
# 2 Ansicht Süd (Blick nach Norden): x horizontal, z vertikal
OX,OY=8000,0
sud=S[:,:,1].max(axis=1)<1000
view(sud,0,2,OX,OY+1000)
txt("ANSICHT SÜD",OX+2775,-1500,220)
oy=OY+1000
dim((0,-911),(5550,-911),(0,-1300),0,OX,oy)
for z0,z1 in [(-911,-127),(-127,0),(0,2000),(2000,2400)]: dim((5550,z0),(5550,z1),(6100,0),90,OX,oy)
dim((0,-911),(0,2400),(-600,0),90,OX,oy)
dim((200,2400),(2604,2400),(0,2900),0,OX,oy); dim((2804,2400),(5294,2400),(0,2900),0,OX,oy)
dim((0,150),(0,250),(-300,0),90,OX,oy); dim((0,250),(0,1787),(-300,0),90,OX,oy)
# 3 Ansicht Ost (Blick nach Westen): y horizontal, z vertikal
OX2,OY2=8000,5200
ost=S[:,:,0].min(axis=1)>4500
view(ost,1,2,OX2,OY2+1000)
txt("ANSICHT OST",OX2+3000,OY2-500,220)
oy2=OY2+1000
dim((0,2400),(6000,2400),(0,2900),0,OX2,oy2)
dim((255,2400),(2897,2400),(0,2650),0,OX2,oy2); dim((3103,2400),(5745,2400),(0,2650),0,OX2,oy2)
# Notizen + Rahmen
notes=["GARAGE CSOPAK – FLACHDACH MIT SONNENSEGEL / LAMELLEN","Format A1, ca. 1:20 – nicht abgreifen, nur Masszahlen gelten – alle Masse in mm",
"Fundamentplatte 5550 x 6000, OK -127, UK -911 (aus Modell)","Stützen 200 x 200, H 2000, auf Fussplatten 200 x 206",
"Dachrahmen H 400 (+2000 bis +2400)","Wandfelder: Riegel 150-250, Pfosten 50 x 70 bis +1787, Lamellen +389 bis +1670",
"West-Seite offen (Einfahrt) – gem. Modell","Skizze aus 3D-DXF abgeleitet – Masse vor Ausführung prüfen"]
for k,n in enumerate(notes): msp.add_text(n,height=130 if k else 170,dxfattribs={"layer":"TEXT"}).set_placement((-1800,-2300-k*230))
msp.add_lwpolyline([(-2200,-4500),(15000,-4500),(15000,9800),(-2200,9800)],close=True,dxfattribs={"layer":"RAHMEN"})
doc.saveas(sys.argv[1])
