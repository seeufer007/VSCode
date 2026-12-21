"""Zuschnitte (DXF) und Gesamtansicht (DXF) für platte_rohr_v2.

Zuschnitte 1:1 in mm, Ebene CUT = Schnittkontur, Ebene NOTE = Beschriftung (ungarisch).
Rohr-Abwicklungen auf dem mittleren Durchmesser (Blechmitte), ohne Schweissnaht-Zugabe.
"""
import math
import build123d as bd
from cad import model
from platte_rohr_v2 import platte_rohr_v2, CORNER_R, WALL_HOLES, WALL_HOLE_D, W, H, ID, OD, WALL, AXIS_L, CAP_HOLE, STUB_AXIS_LEN, STUB_RM

GAP = 60.0          # Abstand zwischen den Teilen
TXT = 14.0          # Schrifthöhe Beschriftung


def label(text, x, y):
    return bd.Pos(x, y) * bd.Text(text, font_size=TXT, align=(bd.Align.MIN, bd.Align.MIN))


def platte():
    a = ID / 2                       # halbe Breite des Ovals
    b = (ID / 2) / math.sin(math.radians(45))  # halbe Höhe (45°-Schnitt)
    f = bd.RectangleRounded(W, H, CORNER_R) - bd.Ellipse(a, b)
    for hx, hz in WALL_HOLES:
        f -= bd.Pos(hx, hz) * bd.Circle(WALL_HOLE_D / 2)
    return f


def deckel():
    return bd.Circle(OD / 2) - bd.Circle(CAP_HOLE / 2)


def abwicklung_rohr(n=72):
    rm = (OD - WALL) / 2             # mittlerer Radius
    c = 2 * math.pi * rm             # abgewickelte Breite
    # Mantellinie: Länge ab Deckel bis 45°-Schnitt = AXIS_L + rm*cos(theta)
    pts = [(c * i / n, AXIS_L + rm * math.cos(2 * math.pi * i / n)) for i in range(n + 1)]
    top = bd.Spline(*pts)
    outline = bd.Wire([bd.Line((0, 0), (c, 0)), bd.Line((c, 0), pts[-1]),
                       top.reversed() if False else bd.Spline(*reversed(pts)),
                       bd.Line(pts[0], (0, 0))])
    return bd.Face(outline), c


def abwicklung_innenrohr(n=72):
    rm = STUB_RM
    c = 2 * math.pi * rm
    # Mantellinie: Länge ab äusserem Ende bis 45°-Schnitt = STUB_AXIS_LEN + rm*cos(theta)
    pts = [(c * i / n, STUB_AXIS_LEN + rm * math.cos(2 * math.pi * i / n)) for i in range(n + 1)]
    outline = bd.Wire([bd.Line((0, 0), (c, 0)), bd.Line((c, 0), pts[-1]),
                       bd.Spline(*reversed(pts)), bd.Line(pts[0], (0, 0))])
    return bd.Face(outline), c


@model
def zuschnitte():
    cut, notes = [], []
    x = 0.0
    # 1 Platte
    p = bd.Pos(x + W / 2, H / 2) * platte()
    cut.append(p); notes.append(label(f"1  LEMEZ {W:.0f}x{H:.0f} t={WALL:.0f}, SAROK R{CORNER_R:.0f}, 4x D{WALL_HOLE_D:.0f}  1 DB", x, H + 20))
    x += W + GAP
    # 2 Deckel
    d = bd.Pos(x + OD / 2, OD / 2) * deckel()
    cut.append(d); notes.append(label(f"2  FEDÉL D{OD:.0f}/D{CAP_HOLE:.0f}  1 DB", x, OD + 20))
    x += OD + GAP
    # 3 Rohr-Abwicklung
    f, c = abwicklung_rohr()
    cut.append(bd.Pos(x, 0) * f)
    notes.append(label(f"3  CSŐ D{OD:.0f}x{WALL:.0f} TERÍTÉK {c:.1f} (KÖZÉPVONAL)  1 DB", x, AXIS_L + (OD - WALL) / 2 + 20))
    x += c + GAP
    # 4 Innenrohr-Abwicklung
    r, c2 = abwicklung_innenrohr()
    cut.append(bd.Pos(x, 0) * r)
    notes.append(label(f"4  BELSŐ CSŐ D{CAP_HOLE:.0f}x{WALL:.0f} TERÍTÉK {c2:.1f} (KÖZÉPVONAL), 45°  1 DB", x, STUB_AXIS_LEN + STUB_RM + 20))
    out = bd.Compound(cut, label="CUT")
    txt = bd.Compound(notes, label="NOTE")
    return bd.Compound(children=[out, txt], label="zuschnitte")


def _view(shape, origin, up, shift):
    vis, hid = shape.project_to_viewport(origin, viewport_up=up)
    mv = lambda es: [bd.Pos(*shift) * e for e in es]
    return mv(vis), mv(hid)


@model
def gesamtansicht():
    s = platte_rohr_v2().shape
    vis, hid, notes = [], [], []
    for (origin, up, shift, name) in [
        ((0, -2000, 0), (0, 0, 1), (0, 0, 0), "ELÖLNÉZET"),
        ((2000, 0, 0), (0, 0, 1), (-520, 0, 0), "OLDALNÉZET"),
        ((1000, -1000, 800), (0, 0, 1), (560, 0, 0), "IZOMETRIA"),
    ]:
        v, h = _view(s, origin, up, shift)
        vis += v; hid += h
        notes.append(label(name, shift[0] - 80, -320))
    return bd.Compound(children=[
        bd.Compound(vis, label="REF"),
        bd.Compound(hid, label="HIDDEN"),
        bd.Compound(notes, label="NOTE"),
    ], label="gesamtansicht")


if __name__ == "__main__":
    zuschnitte()
    gesamtansicht()
