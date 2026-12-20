"""Werkstattzeichnung für platte_rohr_v2 (Auftragsgrundlage)."""
import math
from cad.eng_drawing import Sheet, eng_drawing
from platte_rohr_v2 import (platte_rohr_v2, W, H, T, ID, OD, WALL, AXIS_L,
                            CAP_HOLE, STUB_IN, STUB_L, TUBE_LONG)

S = math.sqrt(0.5)
R = OD / 2


def ax(t, n=0.0):
    """Punkt auf der Rohrachse (Abstand t ab Plattenvorderseite), n mm senkrecht nach oben versetzt."""
    return (0.0, T / 2 + t * S + n * S, -t * S + n * S)


@eng_drawing(out="../out/v2/platte_rohr_v2_zeichnung.pdf")
def platte_rohr_v2_drawing():
    part = platte_rohr_v2().shape
    sheet = Sheet(
        "A2", scale=0.2, title="PLATTE MIT ROHR 45°", part_number="PR-002",
        material="STAHL, ALLE WANDSTAERKEN 2 MM", revision="A",
        general_tolerance="ISO 2768-m",
        notes=[
            f"PLATTE {W:.0f} x {H:.0f} x {T:.0f} MM, OVALER AUSSCHNITT ENTLANG ROHR-INNENKANTE.",
            f"ROHR AUSSEN {OD:.0f} / INNEN {ID:.0f} MM, WAND {WALL:.0f} MM, 45° GESCHNITTEN, "
            f"LANGE SEITE {TUBE_LONG:.0f} MM, KURZE SEITE {TUBE_LONG - 2 * R:.0f} MM.",
            "SCHNITTFLAECHE MITTIG AUF PLATTE, RUNDUM VERSCHWEISST.",
            f"ROHRENDE MIT DECKEL {WALL:.0f} MM VERSCHLOSSEN, BOHRUNG {CAP_HOLE:.0f} MM MITTIG.",
            f"INNENROHR AUSSEN {CAP_HOLE:.0f} / INNEN {CAP_HOLE - 2 * WALL:.0f} MM, LAENGE "
            f"{STUB_IN + STUB_L:.0f} MM ({STUB_IN:.0f} INNEN, {STUB_L - WALL:.0f} AUSSEN AB DECKEL), "
            "MIT DECKEL VERSCHWEISST.",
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
    # Seitenansicht: 45°, Ausladung, Lage Rohrende
    right.angle(ax(-R, R), (0, T / 2, R / S - 80), ax(100, R), offset=30)
    right.dim((0, T / 2, -H / 2), ax(AXIS_L + STUB_L - WALL, CAP_HOLE / 2), orientation="h")
    right.dim((0, -T / 2, -H / 2), ax(AXIS_L + STUB_L - WALL, -CAP_HOLE / 2), orientation="v")
    right.note(f"ROHR {OD:.0f}x{WALL:.0f}", ax(AXIS_L / 2 - R, R))
    right.note(f"INNENROHR {CAP_HOLE:.0f}x{WALL:.0f}", ax(AXIS_L + 60, CAP_HOLE / 2))
    return sheet


if __name__ == "__main__":
    platte_rohr_v2_drawing()
