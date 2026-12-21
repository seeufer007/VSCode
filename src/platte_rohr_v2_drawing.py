"""Werkstattzeichnung für platte_rohr_v2 (Auftragsgrundlage), Beschriftung ungarisch."""
import math
import re
from ezdxf.layouts.layout import BaseLayout
from cad.eng_drawing import Sheet, eng_drawing
from platte_rohr_v2 import (CORNER_R, WALL_HOLES, platte_rohr_v2, W, H, T, ID, OD, WALL, AXIS_L,
                            CAP_HOLE, STUB_L, STUB_GAP, STUB_LONG, STUB_SHORT, TUBE_LONG,
                            WALL_HOLE_D, WALL_HOLE_EDGE)

S = math.sqrt(0.5)

# Feste Beschriftungen des Zeichenwerkzeugs auf Ungarisch setzen
_HU = [
    (r"^NOTES:", "MEGJEGYZÉSEK:"), (r"^SCALE ", "M "), (r"FIRST ANGLE", "EURÓPAI VETÍTÉS"),
    (r"^SHEET (\d+) OF (\d+)", r"\1/\2 LAP"), (r"REV ", "VÁLT. "), (r"^ISOMETRIC", "IZOMETRIA"),
    (r"^TOP$", "FELÜLNÉZET"), (r"^FRONT$", "ELÖLNÉZET"), (r"^RIGHT$", "OLDALNÉZET"),
    (r"^LEFT$", "OLDALNÉZET"), (r"^BOTTOM$", "ALULNÉZET"), (r"THRU", "ÁTMENŐ"),
]
_add_text = BaseLayout.add_text


def _add_text_de(self, text, *a, **k):
    for pat, rep in _HU:
        text = re.sub(pat, rep, text)
    return _add_text(self, text, *a, **k)


BaseLayout.add_text = _add_text_de
R = OD / 2


def ax(t, n=0.0):
    """Punkt auf der Rohrachse (Abstand t ab Plattenvorderseite), n mm senkrecht nach oben versetzt."""
    return (0.0, T / 2 + t * S + n * S, -t * S + n * S)


@eng_drawing(out="../out/v2/platte_rohr_v2_rajz_hu.pdf")
def rajz():
    part = platte_rohr_v2().shape
    sheet = Sheet(
        "A2", scale=0.2, title="LEMEZ 45°-OS CSŐVEL", part_number="PR-002",
        material="ACÉL, MINDEN FALVASTAGSÁG 2 MM", revision="G",
        projection="FIRST ANGLE",
        notes=[
            "ÁLTALÁNOS TŰRÉSEK ISO 2768-m SZERINT, HA MÁSKÉNT NINCS MEGADVA.",
            f"LEMEZ {W:.0f} x {H:.0f} x {T:.0f} MM, SARKOK R{CORNER_R:.0f} LEKEREKÍTVE (KONCENTRIKUS A FURATOKKAL), OVÁLIS KIVÁGÁS A CSŐ BELSŐ ÉLE MENTÉN.",
            f"{len(WALL_HOLES)} DB {WALL_HOLE_D:.0f} MM-ES FURAT A FALI RÖGZÍTÉSHEZ, "
            f"MINDKÉT SZÉLTŐL {WALL_HOLE_EDGE:.0f} MM-RE.",
            f"CSŐ KÜLSŐ {OD:.0f} / BELSŐ {ID:.0f} MM, FAL {WALL:.0f} MM, 45°-BAN VÁGVA, "
            f"HOSSZÚ OLDAL {TUBE_LONG:.0f} MM, RÖVID OLDAL {TUBE_LONG - 2 * R:.0f} MM.",
            "A VÁGOTT FELÜLET KÖZÉPEN A LEMEZEN, KÖRBEHEGESZTVE.",
            f"A CSŐVÉG {WALL:.0f} MM-ES FEDÉLLEL LEZÁRVA, KÖZÉPEN {CAP_HOLE:.0f} MM-ES FURAT.",
            f"BELSŐ CSŐ KÜLSŐ {CAP_HOLE:.0f} / BELSŐ {CAP_HOLE - 2 * WALL:.0f} MM, BELÜL 45°-BAN "
            f"A LEMEZZEL PÁRHUZAMOSAN VÁGVA, {STUB_GAP:.0f} MM-RE A LEMEZ ELŐLAPJÁTÓL; "
            f"HOSSZÚ OLDAL {STUB_LONG:.1f} MM, RÖVID OLDAL {STUB_SHORT:.1f} MM; "
            f"{STUB_L - WALL:.0f} MM KILÓG A FEDÉLBŐL, A FEDÉLHEZ HEGESZTVE.",
        ],
    )
    top, front, right, iso = sheet.three_views(part, iso=True)
    # Plattenmasse
    front.dim((-W / 2, T / 2, H / 2), (W / 2, T / 2, H / 2), orientation="h")
    front.dim((-W / 2, T / 2, -H / 2), (-W / 2, T / 2, H / 2), orientation="v")
    # ovaler Ausschnitt (Rohr-Innenkante) in der Plattenebene
    hi = (ID / 2) / S
    front.dim((-ID / 2, T / 2, 0), (ID / 2, T / 2, 0))
    front.dim((0, T / 2, hi), (0, T / 2, -hi), orientation="v")
    front.dim((0, T / 2, H / 2), (0, T / 2, hi), orientation="v")
    # Bohrungen Wandbefestigung
    hx, hz = W / 2 - WALL_HOLE_EDGE, H / 2 - WALL_HOLE_EDGE
    front.note(f"4× R{CORNER_R:.0f}", (-W / 2 + CORNER_R * (1 - S), T / 2, H / 2 - CORNER_R * (1 - S)), offset=(-25, 15))
    front.hole((hx, T / 2, hz), WALL_HOLE_D, thru=True, count=len(WALL_HOLES))
    front.dim((W / 2, T / 2, -H / 2), (hx, T / 2, -hz), orientation="h")
    front.dim((W / 2, T / 2, -H / 2), (hx, T / 2, -hz), orientation="v")
    # Seitenansicht: 45°, Ausladung, Lage Rohrende
    right.angle(ax(-R, R), (0, T / 2, R / S - 80), ax(100, R), offset=30)
    right.dim((0, T / 2, -H / 2), ax(AXIS_L + STUB_L - WALL, CAP_HOLE / 2), orientation="h")
    _cut = ax(STUB_GAP / S + CAP_HOLE / 2, -CAP_HOLE / 2)  # Unterkante 45°-Schnitt Innenrohr
    right.dim((0, T / 2, _cut[2]), _cut, orientation="h", offset=-60)
    right.note(f"CSŐ {OD:.0f}x{WALL:.0f}", ax(AXIS_L / 2 - R, R))
    right.note(f"BELSŐ CSŐ ⌀{CAP_HOLE:.0f}x{WALL:.0f}, BELSŐ ⌀{CAP_HOLE - 2 * WALL:.0f}", ax(AXIS_L + 60, -CAP_HOLE / 2), offset=(-45, -30))
    return sheet


if __name__ == "__main__":
    rajz()
