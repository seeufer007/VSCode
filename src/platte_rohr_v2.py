"""Neues Konzept: Platte 300 x 400 x 2 mm, Rohr 300 mm mit 45°-Schnitt oben.

- Rohr innen Ø224, Wand 2 mm (aussen Ø228), aus 290 mm Rohr: die lange Seite
  bleibt 300 mm, der 45°-Schnitt ergibt eine ovale Fläche.
- Die ovale Schnittfläche sitzt mittig auf der Plattenvorderseite (verschweisst).
- Die Platte ist entlang der Rohrinnenkante oval ausgeschnitten.
- Innenrohr innen parallel zur Platte 45° abgeschnitten, Schnitt 40 mm vor der Plattenvorderseite.
- Stutzen 100 mm (innen Ø150, aussen Ø154, Wand 2) im Deckelloch, ab Deckelinnenseite nach aussen.
- Plattenecken R20 (konzentrisch zu den Bohrungen).
- 4 Bohrungen Ø6 für Wandbefestigung, 20 mm von beiden Kanten.
- Unteres Rohrende mit 2-mm-Deckel verschlossen, Bohrung Ø154 mittig.
"""
import math
import build123d as bd
from cad import model

W, H, T = 300.0, 400.0, 2.0
ID, WALL = 224.0, 2.0
OD = ID + 2 * WALL
TUBE_LONG = 290.0          # Rohrlänge an der langen Seite
ANGLE = 45.0
CAP_HOLE = 154.0           # Deckelloch = Aussendurchmesser Innenrohr
STUB_ID = CAP_HOLE - 2 * WALL  # Innenrohr innen 150 mm
CORNER_R = 20.0           # Eckenradius Platte, konzentrisch zu den Bohrungen
WALL_HOLE_D = 6.0          # 4 Bohrungen für Wandbefestigung
WALL_HOLE_EDGE = 20.0      # Abstand Bohrungsmitte zu beiden Plattenkanten
WALL_HOLES = [(sx * (W / 2 - WALL_HOLE_EDGE), sz * (H / 2 - WALL_HOLE_EDGE)) for sx in (-1, 1) for sz in (-1, 1)]
STUB_GAP = 40.0           # 45°-Schnitt Innenrohr: Abstand zur Plattenvorderseite
STUB_L = 100.0             # Stutzen im Deckelloch: aussen Ø150, Wand 2 mm, 100 mm lang
R = OD / 2
AXIS_L = TUBE_LONG - R * math.tan(math.radians(ANGLE))  # Achslänge ab Ovalmitte
Z_CUT = STUB_GAP / math.sin(math.radians(ANGLE))         # Achslage des Innenrohr-Schnitts
STUB_END = AXIS_L - WALL + STUB_L                         # Achslage äusseres Innenrohrende
STUB_RM = (CAP_HOLE - WALL) / 2
STUB_AXIS_LEN = STUB_END - Z_CUT                          # Länge auf der Achse
STUB_LONG = STUB_AXIS_LEN + CAP_HOLE / 2                  # lange Mantellinie (aussen)
STUB_SHORT = STUB_AXIS_LEN - CAP_HOLE / 2                 # kurze Mantellinie (aussen)


def placed(solid):
    # Ursprung: Plattenmitte auf der Vorderseite; lokale +Z: nach vorn und 45° nach unten
    return bd.Pos(0, T / 2, 0) * bd.Rot(-(90 + ANGLE), 0, 0) * solid


def cyl(r, z0, z1):
    return bd.Pos(0, 0, (z0 + z1) / 2) * bd.Cylinder(r, z1 - z0)


@model
def platte_rohr_v2():
    front = bd.Pos(0, 500 + T / 2, 0) * bd.Box(1000, 1000, 1000)  # y >= Vorderseite
    bore = placed(cyl(ID / 2, -400, AXIS_L + 1))
    rohr = (placed(cyl(R, -400, AXIS_L)) & front) - bore
    deckel = placed(cyl(R, AXIS_L - WALL, AXIS_L) - cyl(CAP_HOLE / 2, AXIS_L - WALL, AXIS_L))
    # Stutzen: steckt bündig ab Deckelinnenseite im Loch und ragt nach aussen
    z0 = AXIS_L - WALL
    z_in = Z_CUT - CAP_HOLE  # genug Vorlauf, dann parallel zur Platte abschneiden
    stutzen = placed(cyl(CAP_HOLE / 2, z_in, z0 + STUB_L) - cyl(CAP_HOLE / 2 - WALL, z_in, z0 + STUB_L))
    stutzen &= bd.Pos(0, 500 + T / 2 + STUB_GAP, 0) * bd.Box(1000, 1000, 1000)
    platte = bd.extrude(bd.Plane.XZ * bd.RectangleRounded(W, H, CORNER_R), amount=T / 2, both=True) - bore
    for hx, hz in WALL_HOLES:
        platte -= bd.Pos(hx, 0, hz) * bd.Rot(90, 0, 0) * bd.Cylinder(WALL_HOLE_D / 2, T * 2)
    part = platte + rohr + deckel + stutzen
    part.label = "platte_rohr_v2"
    part.color = "#8a9199"
    assert len(part.solids()) == 1
    return part


if __name__ == "__main__":
    platte_rohr_v2()
