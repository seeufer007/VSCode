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

Z_HI, Z_LO = 2400, 2150
SHED = [(255, 1850), (2000, 3850), (4000, 5595)]
# ---------- 1 Dachaufsicht ----------
rect(0, 0, L, B, "BESTAND")
rect(0, 55, 5494, 5945, "BESTAND"); rect(200, 255, 5294, 5745, "BESTAND")
for x in (0, 2604, 5294):
    for y in (55, 5745): rect(x, y, x+200, y+200, "BESTAND")
for k, (yh, yl) in enumerate(SHED):
    rect(200, yh, 5294, yl, "SEGEL")
    for x in (900, 2600, 4300): arrow(x, yh+300, x, yl-200)
    txt(f"SEGMENT {k+1}", 1700, (yh+yl)/2, 140)
    rect(200, yl, L+120, yl+150, "ENTWAESSERUNG")
    for x in range(1200, 5200, 1400): arrow(x, yl+75, x+700, yl+75)
    m.add_circle((L+60, yl+75), 45, dxfattribs={"layer": "ENTWAESSERUNG"})
    if yh > 300: rect(200, yh-30, 5294, yh+30, "TRAGWERK")
    dim((0, yh), (0, yl), (-500, 0), 90); dim((0, yl), (0, yl+150), (-500, 0), 90)
txt("KEHLRINNE → OST", 3800, SHED[0][1]+400, 110)
txt("FALLROHRE DN80", L+500, 3000, 110, 90)
dim((0, 0), (L, 0), (0, -450)); dim((0, 0), (0, B), (-1000, 0), 90)
txt("DACHAUFSICHT – SHEDDACH IN BALKENHÖHE, 3 SEGMENTE", L/2, -1150, 200)

# ---------- 2 Schnitt West (Blick nach Osten): y horizontal, z vertikal ----------
OX, OY = 8200, 1000
rect(0, -911, B, -127, "BESTAND", OX, OY); rect(0, -127, B, 0, "BESTAND", OX, OY)
for y in (55, 5745): rect(y, 0, y+200, 2000, "BESTAND", OX, OY)
rect(55, 2000, 5945, TOP, "BESTAND", OX, OY)
for yh, yl in SHED:
    ln((yh, Z_HI), (yl+40, Z_LO-6), "SEGEL", OX, OY)
    poly([(yl, Z_LO+10), (yl, Z_LO-120), (yl+150, Z_LO-120), (yl+150, Z_LO+10)], "ENTWAESSERUNG", OX, OY, close=False)
    if yh > 300: rect(yh-30, Z_HI-100, yh+30, Z_HI, "TRAGWERK", OX, OY)
    arrow((yh+yl)/2-500, Z_HI-(((yh+yl)/2-500-yh)/(yl-yh))*(Z_HI-Z_LO)+200, (yh+yl)/2+500, Z_HI-(((yh+yl)/2+500-yh)/(yl-yh))*(Z_HI-Z_LO)+200, ox=OX, oy=OY)
yh, yl = SHED[1]
dim((yh, Z_HI), (yl, Z_HI), (0, Z_HI+350), 0, OX, OY)
dim((yl, Z_HI), (yl+150, Z_HI), (0, Z_HI+350), 0, OX, OY)
dim((B, Z_LO), (B, Z_HI), (B+400, 0), 90, OX, OY)
dim((B, 2000), (B, Z_LO), (B+400, 0), 90, OX, OY)
dim((B, -911), (B, 2000), (B+400, 0), 90, OX, OY)
sl = (Z_HI-Z_LO)/(yl-yh)
txt(f"QUERNEIGUNG {Z_HI-Z_LO} / {yl-yh} = {sl*100:.1f} % (≈ {math.degrees(math.atan(sl)):.1f}°)", OX+B/2, OY+Z_HI+900, 150)
txt("SCHNITT QUER (BLICK NACH OST)", OX+B/2, OY-1400, 200)
txt("SÜD", OX+300, OY-600, 120); txt("NORD", OX+B-300, OY-600, 120)

# ---------- Detail Kehlrinne ----------
DX, DY = 16600, 3200
poly([(0, 60), (0, -120), (150, -120), (150, 130)], "ENTWAESSERUNG", DX, DY, close=False)
ln((-700, 60+700*0.157), (40, -6), "SEGEL", DX, DY)
rect(120, 130, 180, 230, "TRAGWERK", DX, DY)
ln((150, 230), (900, 230+0), "SEGEL", DX, DY)
txt("DETAIL KEHLRINNE (ca. 1:10)", DX+100, DY-700, 140)
for i, t in enumerate(["Segel unten mit Tropfkante über Rinne,", "oben in Kederschiene am Firstträger.", "Rinne 150 x 120, Gefälle 1 % nach Ost,", "Auslauf durch Ostbalken in Fallrohr."]):
    txt(t, DX+100, DY-950-i*180, 100)

# ---------- Notizen ----------
notes = ["KONZEPT SEGELDACH – GARAGE CSOPAK – FINAL (SHEDDACH IN BALKENHÖHE)",
 "Dach liegt vollständig im Dachrahmen (+2000 bis +2400), keine Masten über dem Rahmen.",
 "3 Segmente in Längsrichtung West–Ost (5094 x 1595 / 1850 / 1595), Querneigung nach Norden, 90° zur Rev A gedreht.",
 f"Segel oben +{Z_HI} an Firstträger 60x100 (bzw. Südbalken), unten +{Z_LO} über Kehlrinne – Neigung 13.5–15.7 % (≈ 7.7–8.9°).",
 "Wasserführung: jede Kehlrinne (150 x 120) mit 1 % Gefälle nach Ost, Auslauf durch Ostbalken, 3 Fallrohre DN80 an der hinteren Wand.",
 "Segel: PVC-beschichtetes Polyestergewebe, Kederränder, ringsum in Kederschienen gespannt.",
 "Firstträger y = 2000 / 4000 spannen 5094 mm zwischen West- und Ostbalken – Statik prüfen (Wind/Schnee).",
 "Konzeptskizze – Masse, Querschnitte und Befestigung vor Ausführung durch Fachplaner prüfen."]
for k, n in enumerate(notes): m.add_text(n, height=170 if k == 0 else 120, dxfattribs={"layer": "TEXT"}).set_placement((-1200, -2000-k*230))
rect(-1800, -4400, 18600, 7600, "RAHMEN")
doc.saveas(sys.argv[1])
