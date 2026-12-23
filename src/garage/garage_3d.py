"""3D-Modell Garage Csopak, Segeldach als Sheddach in Balkenhöhe, Kehlrinnen nach Osten."""
import math
import build123d as bd
from cad import model

L, B, TOP, RISE = 5550.0, 6000.0, 2400.0, 850.0
POSTS = [(0, 55), (2604, 55), (5294, 55), (0, 5745), (2604, 5745), (5294, 5745), (5294, 2897)]
Z_HI, Z_LO = 2400.0, 2150.0          # Segel oben / unten innerhalb Balkenhöhe
SHED = [(255.0, 1850.0), (2000.0, 3850.0), (4000.0, 5595.0)]  # (Firstkante y, Kehle y)


def box(x0, y0, z0, x1, y1, z1, color):
    b = bd.Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * bd.Box(x1 - x0, y1 - y0, z1 - z0)
    b.color = color
    return b


def z_roof(x):  # Unterkante Segel/Sparren-Oberkante
    return TOP + RISE * (1 - (x - 100) / (L - 100))


def sloped(y0, y1, t, color, dz=0.0):
    # Platte von x=100 (oben) bis x=L (unten), Breite y0..y1, Dicke t
    run = L - 100
    ln = math.hypot(run, RISE)
    ang = math.degrees(math.atan2(RISE, run))
    p = bd.Pos(100 + run / 2, (y0 + y1) / 2, TOP + RISE / 2 + t / 2 + dz) * bd.Rot(0, ang, 0) * bd.Box(ln, y1 - y0, t)
    p.color = color
    return p


@model
def garage_csopak():
    steel, conc, sail, wood, gut = "#5b6470", "#b9b4aa", "#e8e2d0", "#8b6b4a", "#7d8c99"
    parts = [box(0, 0, -911, L, B, -127, conc)]
    for x, y in POSTS:
        parts.append(box(x, y, -127, x + 200, y + 206, 0, steel))
        parts.append(box(x, y, 0, x + 200, y + 200, 2000, steel))
    # Dachrahmen H400 umlaufend
    parts += [box(0, 55, 2000, L - 56, 255, TOP, steel), box(0, 5745, 2000, L - 56, 5945, TOP, steel),
              box(0, 55, 2000, 200, 5945, TOP, steel), box(5294, 55, 2000, 5494, 5945, TOP, steel)]
    # Wandfelder (Lamellen) Süd rechts, Nord, Ost
    def wall_x(x0, x1, y):
        out = [box(x0, y, 150, x1, y + 100, 250, wood)]
        for k in range(10):
            z = 389 + k * 128
            out.append(box(x0, y + 20, z, x1, y + 80, z + 70, wood))
        return out
    parts += wall_x(2804, 5294, 105) + wall_x(200, 2604, 5795) + wall_x(2804, 5294, 5795)
    def wall_y(y0, y1, x):
        out = [box(x, y0, 150, x + 100, y1, 250, wood)]
        for k in range(10):
            z = 389 + k * 128
            out.append(box(x + 20, y0, z, x + 80, y1, z + 70, wood))
        return out
    parts += wall_y(255, 2897, 5344) + wall_y(3103, 5745, 5344)
    # Segeldach in Balkenhöhe (+2000..+2400), Sheddach: 3 Segmente W-O, Querneigung, Kehlrinnen nach Osten
    for y_hi, y_lo in SHED:
        run = y_lo - y_hi
        drop = Z_HI - Z_LO
        ln = math.hypot(run, drop)
        ang = math.degrees(math.atan2(drop, run))
        sg = bd.Pos((200 + 5294) / 2, (y_hi + y_lo) / 2, (Z_HI + Z_LO) / 2 + 2) * bd.Rot(-ang, 0, 0) * bd.Box(5294 - 200, ln, 3)
        sg.color = sail
        parts.append(sg)
        if y_hi > 300:
            parts.append(box(200, y_hi - 30, Z_HI - 100, 5294, y_hi + 30, Z_HI, steel))   # Firstträger 60x100
        parts.append(box(200, y_lo, Z_LO - 120, L + 120, y_lo + 150, Z_LO - 105, gut))    # Kehlrinne Boden
        parts.append(box(200, y_lo + 135, Z_LO - 120, L + 120, y_lo + 150, Z_LO + 10, gut))
        fr = bd.Pos(L + 60, y_lo + 75, (Z_LO - 120 - 127) / 2) * bd.Cylinder(40, Z_LO - 120 + 127)
        fr.color = gut
        parts.append(fr)
    c = bd.Compound(children=parts, label="garage_csopak")
    return c


if __name__ == "__main__":
    garage_csopak()
