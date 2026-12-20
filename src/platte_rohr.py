"""Stahlplatte 300 x 400 x 2 mm mit 45°-Rohr, einseitig bündig abgeschnitten und verbunden.

Annahmen: Rohr innen Ø201, Wand 2 mm (aussen Ø205), mittig; 280 mm = Achslänge ab Plattenrückseite.
Unteres Rohrende mit 2-mm-Deckel verschlossen, Bohrung Ø150 mittig.
Alles zu einem Körper verschweisst (ein Solid).
"""
import math
import build123d as bd
from cad import model

W, H, T = 300.0, 400.0, 2.0
ID, WALL, L = 201.0, 2.0, 280.0
OD = ID + 2 * WALL  # 205 mm
ANGLE = 45.0
CAP_HOLE = 150.0  # Bohrung im Deckel am Rohrende


def placed(solid):
    # lokale +Z -> schräg nach vorn (+Y) und unten (-Z), 45°
    return bd.Pos(0, -T / 2, 0) * bd.Rot(-(90 + ANGLE), 0, 0) * solid


def tube_solid(r, extra=80.0):
    return bd.Pos(0, 0, (L - extra) / 2) * bd.Cylinder(r, L + extra)


@model
def platte_rohr():
    keep = bd.Pos(0, 500 - T / 2, 0) * bd.Box(1000, 1000, 1000)  # y >= Rückseite
    outer = placed(tube_solid(OD / 2)) & keep
    inner = placed(tube_solid(OD / 2 - WALL, 200)) 
    plate = bd.Box(W, T, H) - outer
    rohr = outer - inner
    # Deckel (2 mm) am unteren Rohrende, innerhalb der 280 mm, mit Bohrung
    deckel = placed(bd.Pos(0, 0, L - WALL / 2) * (bd.Cylinder(OD / 2, WALL) - bd.Cylinder(CAP_HOLE / 2, WALL)))
    part = (plate + rohr) - inner + deckel
    part.label = "platte_rohr"
    part.color = "#8a9199"
    assert len(part.solids()) == 1
    bb = part.bounding_box()
    assert abs(bb.size.X - W) < 0.01 and abs(bb.max.Z - H / 2) < 0.01
    return part


if __name__ == "__main__":
    platte_rohr()
