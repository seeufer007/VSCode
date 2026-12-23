"""3D-Modell Garage Csopak mit Segeldach (vereinfacht, aus Bestands-DXF + Konzept Segeldach)."""
import math
import build123d as bd
from cad import model

L, B, TOP, RISE = 5550.0, 6000.0, 2400.0, 850.0
POSTS = [(0, 55), (2604, 55), (5294, 55), (0, 5745), (2604, 5745), (5294, 5745), (5294, 2897)]
SEG_Y = [0.0, 2000.0, 4000.0, 6000.0]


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
    # Segeldach: Masten West, Sparren, 3 Segel
    for y in SEG_Y:
        yc = min(max(y, 50), B - 50)
        parts.append(box(50, yc - 50, TOP, 150, yc + 50, TOP + RISE, steel))
        parts.append(sloped(yc - 30, yc + 30, 100, steel, dz=-100))
    for y0, y1 in zip(SEG_Y, SEG_Y[1:]):
        parts.append(sloped(y0 + 40, y1 - 40, 3, sail, dz=5))
    # Rinne + Fallrohre Ost
    parts.append(box(L, 0, TOP - 200, L + 180, B, TOP - 185, gut))
    parts.append(box(L + 165, 0, TOP - 200, L + 180, B, TOP - 60, gut))
    for y in (150, 3000, 5850):
        fr = bd.Pos(L + 90, y, (TOP - 200 - 127) / 2 - 127 / 2 + 63) * bd.Cylinder(40, TOP - 200 + 127)
        fr.color = gut
        parts.append(fr)
    c = bd.Compound(children=parts, label="garage_csopak")
    return c


if __name__ == "__main__":
    garage_csopak()
