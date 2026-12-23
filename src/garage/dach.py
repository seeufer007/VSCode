"""Konzept Segeldach Garage Csopak: 3 Segelsegmente, Gefälle nach Osten (hintere Wand), Rinne + Fallrohre."""
import sys, math, ezdxf
from ezdxf.enums import TextEntityAlignment
L, B = 5550, 6000            # Grundriss x (West->Ost) / y (Süd->Nord)
TOP = 2400                    # OK Dachrahmen Bestand
RISE = 850                    # Masten vorne (West) -> Gefälle
N = 3                         # Segmente
SEG = B / N
slope = RISE / L
doc = ezdxf.new("R2010", setup=True); doc.units = ezdxf.units.MM
for n, c in [("BESTAND", 8), ("SEGEL", 5), ("TRAGWERK", 7), ("ENTWAESSERUNG", 4), ("BEMASSUNG", 1), ("TEXT", 3), ("RAHMEN", 8)]:
    doc.layers.add(n, color=c)
m = doc.modelspace()
ds = doc.dimstyles.duplicate_entry("EZDXF", "GAR"); ds.dxf.dimtxt = 120; ds.dxf.dimasz = 90; ds.dxf.dimexe = 60; ds.dxf.dimexo = 40; ds.dxf.dimdec = 0; ds.dxf.dimlfac = 1
def ln(a, b, lay, ox=0, oy=0): m.add_line((a[0]+ox, a[1]+oy), (b[0]+ox, b[1]+oy), dxfattribs={"layer": lay})
def poly(pts, lay, ox=0, oy=0, close=True): m.add_lwpolyline([(x+ox, y+oy) for x, y in pts], close=close, dxfattribs={"layer": lay})
def rect(x0, y0, x1, y1, lay, ox=0, oy=0): poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], lay, ox, oy)
def dim(p1, p2, base, ang=0, ox=0, oy=0):
    m.add_linear_dim(base=(base[0]+ox, base[1]+oy), p1=(p1[0]+ox, p1[1]+oy), p2=(p2[0]+ox, p2[1]+oy), angle=ang, dimstyle="GAR", dxfattribs={"layer": "BEMASSUNG"}).render()
def txt(t, x, y, h=150, rot=0, al=TextEntityAlignment.MIDDLE_CENTER):
    m.add_text(t, height=h, rotation=rot, dxfattribs={"layer": "TEXT"}).set_placement((x, y), align=al)
def arrow(x0, y0, x1, y1, lay="ENTWAESSERUNG", ox=0, oy=0):
    ln((x0, y0), (x1, y1), lay, ox, oy); a = math.atan2(y1-y0, x1-x0)
    for s in (+1, -1): ln((x1, y1), (x1-180*math.cos(a+s*0.4), y1-180*math.sin(a+s*0.4)), lay, ox, oy)

# ---------- 1 Dachaufsicht ----------
rect(0, 0, L, B, "BESTAND")
for x in (0, 2604, 5294):
    for y in (55, 5745): rect(x, y, x+200, y+200, "BESTAND")
rect(5294, 2897, 5494, 3103, "BESTAND")
for k in range(N):
    y0, y1 = k*SEG+40, (k+1)*SEG-40
    poly([(100, y0), (L, y0), (L, y1), (100, y1)], "SEGEL")
    for x in range(800, L-500, 1500): arrow(x, (y0+y1)/2, x+900, (y0+y1)/2)
    txt(f"SEGMENT {k+1}", 1400, (y0+y1)/2+300, 140)
for k in range(N+1):                      # Sparren / Segelränder + Masten West
    y = min(max(k*SEG, 50), B-50)
    ln((100, y), (L, y), "TRAGWERK")
    rect(0, y-50, 200, y+50, "TRAGWERK")
rect(L, 0, L+180, B, "ENTWAESSERUNG")      # Rinne Ost
for y in (150, 3000, 5850):
    m.add_circle((L+90, y), 50, dxfattribs={"layer": "ENTWAESSERUNG"})
txt("RINNE", L+400, B/2+800, 130, 90)
txt("FALLROHR DN80", L+700, 3000, 110, 90)
dim((0, 0), (L, 0), (0, -450)); dim((L, 0), (L+180, 0), (0, -450))
for k in range(N): dim((0, k*SEG), (0, (k+1)*SEG), (-500, 0), 90)
dim((0, 0), (0, B), (-900, 0), 90)
txt("DACHAUFSICHT – SEGELDACH, 3 SEGMENTE", L/2, -1150, 200)
txt("GEFÄLLE → OST (HINTERE WAND)", L/2, B+300, 150)

# ---------- 2 Ansicht Süd (Schnitt) ----------
OX, OY = 8200, 1000
rect(0, -911, L, -127, "BESTAND", OX, OY); rect(0, -127, L, 0, "BESTAND", OX, OY)
for x in (0, 2604, 5294): rect(x, 0, x+200, 2000, "BESTAND", OX, OY)
rect(0, 2000, L, TOP, "BESTAND", OX, OY)
rect(50, TOP, 150, TOP+RISE, "TRAGWERK", OX, OY)                       # Mast West
ln((100, TOP+RISE), (L, TOP), "TRAGWERK", OX, OY)                       # Sparren
ln((100, TOP+RISE+30), (L+60, TOP-9+30), "SEGEL", OX, OY)               # Segel
poly([(L, TOP-60), (L, TOP-200), (L+180, TOP-200), (L+180, TOP-60)], "ENTWAESSERUNG", OX, OY, close=False)
rect(L+40, -127, L+140, TOP-200, "ENTWAESSERUNG", OX, OY)              # Fallrohr
for k in range(1, 4):
    x = k*L/4; arrow(x-500, TOP+RISE*(1-(x-500)/L)+250, x+500, TOP+RISE*(1-(x+500)/L)+250, ox=OX, oy=OY)
dim((0, TOP), (0, TOP+RISE), (-400, 0), 90, OX, OY)
dim((L, -911), (L, TOP), (L+700, 0), 90, OX, OY)
dim((0, -911), (0, TOP+RISE), (-900, 0), 90, OX, OY)
dim((0, TOP+RISE), (L, TOP+RISE), (0, TOP+RISE+500), 0, OX, OY)
txt(f"GEFÄLLE {RISE} / {L} = {slope*100:.1f} % (≈ {math.degrees(math.atan(slope)):.1f}°)", OX+L/2, OY+TOP+RISE+1050, 150)
txt("ANSICHT SÜD – SCHNITT DURCH SEGMENT", OX+L/2, OY-1400, 200)
txt("WEST (EINFAHRT)", OX+600, OY-600, 120); txt("OST (HINTERE WAND)", OX+L-800, OY-600, 120)

# ---------- Detail Rinne ----------
DX, DY = 16200, 3400
poly([(0, 0), (0, -150), (180, -150), (180, 60)], "ENTWAESSERUNG", DX, DY, close=False)
rect(-400, -400, 0, 0, "BESTAND", DX, DY)
ln((-900, 140), (40, -15), "SEGEL", DX, DY)
txt("DETAIL RINNE OST (M ca. 1:10)", DX, DY-900, 140)
for i, t in enumerate(["Segel mit Kederrand, endet 40 mm", "über Rinne (Tropfkante)", "Rinne Alu/Stahl verz. 180x150,", "Gefälle ≥ 3 mm/m zu Fallrohren"]):
    txt(t, DX, DY-1150-i*180, 100)

# ---------- Notizen ----------
notes = ["KONZEPT SEGELDACH – GARAGE CSOPAK",
 f"Segeldach aus {N} Segmenten je {SEG:.0f} mm breit, Länge ca. {math.hypot(L, RISE):.0f} mm (in Gefällerichtung).",
 f"Wasserlauf West → Ost zur hinteren Wand: Masten West +{RISE} mm über OK Rahmen (+{TOP+RISE}), Ost auf OK Rahmen +{TOP}.",
 f"Gefälle {slope*100:.1f} % (≈ {math.degrees(math.atan(slope)):.1f}°) – Empfehlung für Segel mind. 15 %, sonst Wassersackbildung.",
 "Sparren/Segelränder: 4 Stk. Stahlrohr 100x60 (Achsen y = 0 / 2000 / 4000 / 6000), auf Masten 100x100 West und Rahmen Ost.",
 "Segmente: PVC-beschichtetes Polyestergewebe (wasserdicht), Kederränder in Kederschienen an den Sparren, Stösse überlappend/abgedeckt.",
 "Entwässerung: durchgehende Rinne an Ostseite, 3 Fallrohre DN80 (y ≈ 150 / 3000 / 5850), Anschluss an Versickerung/Kanal.",
 "Mittelmasten West (y = 2000 / 4000) belasten Querträger West – Statik prüfen (Wind-/Schneelast!).",
 "Konzeptskizze – Masse, Querschnitte und Befestigung vor Ausführung durch Fachplaner prüfen."]
for k, n in enumerate(notes): m.add_text(n, height=170 if k == 0 else 120, dxfattribs={"layer": "TEXT"}).set_placement((-1200, -2000-k*230))
rect(-1800, -4400, 18200, 7600, "RAHMEN")
doc.saveas(sys.argv[1])
