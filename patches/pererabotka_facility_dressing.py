#!/usr/bin/env python3
"""Add original high-detail office props to the HOPPER facility."""
from pathlib import Path
import sys


def once(source, old, new, label):
    n = source.count(old)
    if n != 1:
        raise SystemExit(f"{label}: expected one anchor, found {n}")
    return source.replace(old, new, 1)


def apply(root: Path) -> None:
    game_path = root / "scripts/game.gd"
    if not game_path.exists():
        raise SystemExit("scripts/game.gd is missing")
    game = game_path.read_text(encoding="utf-8")
    if "HOPPER_FACILITY_DRESSING_V1" in game:
        print("Facility dressing already applied.")
        return

    game = once(game, "\t_add_room_furniture()\n\t_build_restroom()\n",
                "\t_add_room_furniture()\n\t_build_facility_dressing()\n\t_build_restroom()\n",
                "facility dressing call")

    method = '''
func _build_facility_dressing() -> void:
\t# HOPPER_FACILITY_DRESSING_V1: authored small props make the rooms feel occupied.
\tvar dark_plastic := _mat(Color("202729"), 0.42, 0.18)
\tvar warm_plastic := _mat(Color("6a6253"), 0.68, 0.08)
\tvar paper := _mat(Color("c8bea5"), 0.96)
\tvar paper_edge := _mat(Color("8d846f"), 0.94)
\tvar brass := _mat(Color("a88b5d"), 0.32, 0.72)
\tvar screen := _mat(Color("142e32"), 0.2, 0.22, Color("1b5b5e"))
\tvar red := _mat(Color("8c3d34"), 0.58, 0.08)
\tvar ceramic := _mat(Color("aaa28e"), 0.28, 0.0)\n\tvar leaf_mat := _mat(Color("53634a"), 0.94)

\t# Reception: CRT terminal, keyboard, phone, paper tray, pen cup and dying plant.
\t_box_mesh(self, Vector3(1.05, 0.68, 0.12), Vector3(-11.0, 1.53, -11.12), dark_plastic, false)
\t_box_mesh(self, Vector3(0.94, 0.55, 0.045), Vector3(-11.0, 1.55, -11.19), screen, false)
\t_box_mesh(self, Vector3(0.28, 0.12, 0.25), Vector3(-11.0, 1.13, -11.10), dark_plastic, false)
\t_box_mesh(self, Vector3(0.72, 0.055, 0.26), Vector3(-11.0, 1.18, -10.72), dark_plastic, false)
\tfor row in range(3):
\t\tfor col in range(10):
\t\t\t_box_mesh(self, Vector3(0.045, 0.018, 0.045), Vector3(-11.30 + col * 0.067, 1.218, -10.82 + row * 0.075), paper_edge, false)
\t_box_mesh(self, Vector3(0.34, 0.07, 0.22), Vector3(-9.45, 1.20, -11.18), dark_plastic, false)
\t_box_mesh(self, Vector3(0.28, 0.025, 0.17), Vector3(-9.45, 1.245, -11.18), red, false)
\tfor i in range(12):
\t\t_box_mesh(self, Vector3(0.012, 0.025, 0.012), Vector3(-9.57 + i * 0.022, 1.26, -11.18), brass, false)
\t_cylinder(self, 0.07, 0.22, Vector3(-13.0, 1.24, -11.15), ceramic)
\t_cylinder(self, 0.055, 0.06, Vector3(-13.0, 1.37, -11.15), dark_plastic)
\t_box_mesh(self, Vector3(0.55, 0.045, 0.38), Vector3(-12.15, 1.18, -11.0), paper, false)
\t_box_mesh(self, Vector3(0.50, 0.018, 0.34), Vector3(-12.12, 1.21, -11.0), paper_edge, false)
\t_cylinder(self, 0.09, 0.18, Vector3(-9.85, 1.28, -10.92), dark_plastic)
\tfor i in range(4):
\t\t_cylinder(self, 0.012, 0.25, Vector3(-9.90 + i * 0.035, 1.47, -10.92), brass)

\t# Four workstations: separate CRTs, mechanical key rows, desk lamps and abandoned mugs.
\tfor desk_pos in [Vector3(-12, 0, -3), Vector3(-8, 0, -3), Vector3(-12, 0, 3), Vector3(-8, 0, 3)]:
\t\tvar monitor_pos: Vector3 = desk_pos + Vector3(0.0, 1.35, -0.30)
\t\t_box_mesh(self, Vector3(0.92, 0.68, 0.16), monitor_pos, dark_plastic, false)
\t\t_box_mesh(self, Vector3(0.78, 0.52, 0.025), monitor_pos + Vector3(0, 0, -0.095), screen, false)
\t\t_box_mesh(self, Vector3(0.20, 0.12, 0.18), monitor_pos + Vector3(0, -0.40, 0.0), dark_plastic, false)
\t\t_box_mesh(self, Vector3(0.78, 0.045, 0.28), desk_pos + Vector3(0, 1.02, 0.30), dark_plastic, false)
\t\tfor row in range(3):
\t\t\tfor col in range(12):
\t\t\t\t_box_mesh(self, Vector3(0.043, 0.018, 0.052), desk_pos + Vector3(-0.34 + col * 0.062, 1.052, 0.22 + row * 0.075), paper_edge, false)
\t\t_box_mesh(self, Vector3(0.46, 0.035, 0.34), desk_pos + Vector3(-0.66, 1.02, 0.30), paper, false)
\t\t_box_mesh(self, Vector3(0.42, 0.02, 0.30), desk_pos + Vector3(-0.64, 1.05, 0.30), paper_edge, false)
\t\t_cylinder(self, 0.085, 0.18, desk_pos + Vector3(0.78, 1.12, 0.25), ceramic)
\t\t_cylinder(self, 0.07, 0.035, desk_pos + Vector3(0.78, 1.22, 0.25), dark_plastic)
\t\t_cylinder(self, 0.025, 0.025, desk_pos + Vector3(0.78, 1.24, 0.25), brass)
\t\t_cylinder(self, 0.025, 0.48, desk_pos + Vector3(0.82, 1.26, -0.32), brass)
\t\t_box_mesh(self, Vector3(0.52, 0.045, 0.30), desk_pos + Vector3(0.82, 1.50, -0.32), dark_plastic, false)

\t# Security room wall clock with hands, glass rim and a faded minute scale.
\tvar clock_pos := Vector3(0.0, 2.35, -8.78)
\tvar clock_face := _cylinder(self, 0.34, 0.075, clock_pos, ceramic)
\tclock_face.rotation.x = PI * 0.5
\tvar clock_rim := _cylinder(self, 0.39, 0.045, clock_pos + Vector3(0, 0, -0.055), brass)
\tclock_rim.rotation.x = PI * 0.5
\t_box_mesh(self, Vector3(0.025, 0.23, 0.025), clock_pos + Vector3(0.0, 0.10, 0.06), dark_plastic, false)
\t_box_mesh(self, Vector3(0.19, 0.025, 0.025), clock_pos + Vector3(0.08, 0.0, 0.065), red, false)
\tfor i in range(12):
\t\tvar angle := float(i) * TAU / 12.0
\t\t_box_mesh(self, Vector3(0.025, 0.055, 0.018), clock_pos + Vector3(sin(angle) * 0.29, cos(angle) * 0.29, 0.07), dark_plastic, false)

\t# Cork noticeboard and layered employee notices in the central office.
\t_box_mesh(self, Vector3(2.4, 1.42, 0.12), Vector3(-5.4, 1.95, 4.85), warm_plastic, false)
\t_box_mesh(self, Vector3(2.24, 1.26, 0.035), Vector3(-5.4, 1.95, 4.77), paper_edge, false)
\tfor i in range(4):
\t\t_box_mesh(self, Vector3(0.42, 0.62, 0.025), Vector3(-6.20 + i * 0.54, 1.95, 4.73), paper if i % 2 == 0 else ceramic, false)
\t\t_box_mesh(self, Vector3(0.28, 0.025, 0.018), Vector3(-6.20 + i * 0.54, 2.12, 4.705), red, false)
\t\t_cylinder(self, 0.035, 0.035, Vector3(-6.20 + i * 0.54, 2.30, 4.70), brass)
\t_box_mesh(self, Vector3(0.025, 0.95, 0.02), Vector3(-5.4, 1.95, 4.70), red, false)

\t# Workshop pegboard, hanging tools, cable reels and a locked emergency cabinet.
\t_box_mesh(self, Vector3(3.0, 1.65, 0.10), Vector3(-24.2, 1.95, 8.30), warm_plastic, false)
\tfor x in range(11):
\t\tfor y in range(5):
\t\t\t_cylinder(self, 0.018, 0.025, Vector3(-25.5 + x * 0.26, 1.35 + y * 0.25, 8.23), brass)
\tfor i in range(5):
\t\t_box_mesh(self, Vector3(0.075, 0.62, 0.07), Vector3(-25.15 + i * 0.52, 1.78, 8.15), dark_plastic, false)
\t\t_box_mesh(self, Vector3(0.18, 0.08, 0.09), Vector3(-25.15 + i * 0.52, 1.47, 8.15), brass, false)
\t_box_mesh(self, Vector3(0.92, 1.55, 0.48), Vector3(-27.2, 0.78, 7.65), red)
\t_box_mesh(self, Vector3(0.68, 1.18, 0.035), Vector3(-27.2, 0.80, 7.39), dark_plastic, false)
\t_box_mesh(self, Vector3(0.10, 0.16, 0.035), Vector3(-26.88, 0.82, 7.36), brass, false)
\t_box_mesh(self, Vector3(0.55, 0.08, 0.035), Vector3(-27.2, 1.35, 7.35), paper, false)

\t# Plants and waste bins: neglected but lived-in corners, all low-poly and mobile-friendly.
\tfor plant_pos in [Vector3(-14.6, 0.0, -10.0), Vector3(14.6, 0.0, 9.5), Vector3(-20.0, 0.0, -10.5)]:
\t\t_cylinder(self, 0.22, 0.34, plant_pos + Vector3(0, 0.17, 0), red)
\t\tfor i in range(5):
\t\t\tvar leaf := _box_mesh(self, Vector3(0.09, 0.58, 0.12), plant_pos + Vector3(0, 0.62, 0), leaf_mat, false)
\t\t\tleaf.rotation.z = float(i - 2) * 0.28
\t\t\tleaf.rotation.y = float(i) * 0.75
\tfor bin_pos in [Vector3(-15.5, 0.0, 3.8), Vector3(15.8, 0.0, -3.8), Vector3(-22.0, 0.0, 3.0)]:
\t\t_cylinder(self, 0.22, 0.68, bin_pos + Vector3(0, 0.34, 0), dark_plastic)
\t\t_cylinder(self, 0.24, 0.055, bin_pos + Vector3(0, 0.69, 0), brass)
\t\t_box_mesh(self, Vector3(0.14, 0.28, 0.035), bin_pos + Vector3(0, 0.36, -0.205), paper_edge, false)
'''
    anchor = "\nfunc _create_restroom_mirror() -> void:\n"
    if game.count(anchor) != 1:
        raise SystemExit("Could not locate unique room-furniture helper insertion point")
    game = game.replace(anchor, "\n" + method + anchor, 1)
    game_path.write_text(game, encoding="utf-8")
    print("Added reception terminals, keyboards, phones, cups, clock, noticeboard, workshop tools, plants and bins.")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: pererabotka_facility_dressing.py PROJECT_DIR")
    apply(Path(sys.argv[1]))
