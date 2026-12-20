#!/usr/bin/env python3
"""Dress the separate opening park with original outdoor props and subtle motion."""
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
    if "HOPPER_PARK_DRESSING_V1" in game:
        print("Park dressing already applied.")
        return

    old_material_helper = '''func _park_material(color: Color, roughness := 0.9) -> StandardMaterial3D:
\tvar m := StandardMaterial3D.new()
\tm.albedo_color = color
\tm.roughness = roughness
\treturn m
'''
    new_material_helper = '''func _park_material(color: Color, roughness := 0.9, surface_key := "concrete") -> StandardMaterial3D:
\tvar m := StandardMaterial3D.new()
\tm.albedo_color = color
\tm.roughness = roughness
\tif surface_key != "" and ResourceLoader.exists("res://art/materials/" + surface_key + ".png"):
\t\tm.albedo_texture = load("res://art/materials/" + surface_key + ".png")
\t\tm.normal_enabled = true
\t\tm.normal_texture = load("res://art/materials/" + surface_key + "_normal.png")
\t\tm.roughness_texture = load("res://art/materials/" + surface_key + "_roughness.png")
\t\tm.roughness_texture_channel = BaseMaterial3D.TEXTURE_CHANNEL_RED
\t\tm.uv1_scale = Vector3(2.5, 2.5, 1.0)
\treturn m
'''
    game = once(game, old_material_helper, new_material_helper, "park PBR material helper")
    park_material_replacements = {
        '_park_material(Color("465448"))': '_park_material(Color("465448"), 0.96, "")',
        '_park_material(Color("77766d"))': '_park_material(Color("77766d"), 0.92, "concrete")',
        '_park_material(Color("77756c"))': '_park_material(Color("77756c"), 0.92, "concrete")',
        '_park_material(Color("514337"))': '_park_material(Color("514337"), 0.92, "wood")',
        '_park_material(Color("292f31"), 0.65)': '_park_material(Color("292f31"), 0.65, "steel")',
        '_park_material(Color("34484a"), 0.28)': '_park_material(Color("34484a"), 0.28, "")',
        '_park_material(Color("d4b77a"), 0.45)': '_park_material(Color("d4b77a"), 0.45, "paint")',
        '_park_material(Color("171c1d"))': '_park_material(Color("171c1d"), 0.9, "paint")',
        '_park_material(Color("d8d0b8"))': '_park_material(Color("d8d0b8"), 0.96, "plaster")',
        '_park_material(Color("252c30"))': '_park_material(Color("252c30"), 0.94, "fabric")',
        '_park_material(Color("202326"))': '_park_material(Color("202326"), 0.94, "fabric")',
        '_park_material(Color("a98269"))': '_park_material(Color("a98269"), 0.92, "")',
        '_park_material(Color("242322"))': '_park_material(Color("242322"), 0.94, "fabric")',
        '_park_material(Color("9b3d32"), 0.34)': '_park_material(Color("9b3d32"), 0.34, "paint")',
        '_park_material(Color("b8b8ad"), 0.28)': '_park_material(Color("b8b8ad"), 0.28, "steel")',
        '_park_material(Color("777b76"), 0.4)': '_park_material(Color("777b76"), 0.4, "steel")',
    }
    for old, new in park_material_replacements.items():
        game = game.replace(old, new)

    game = once(game, "var intro_can_root: Node3D\n",
                "var intro_can_root: Node3D\nvar park_swing_root: Node3D\n",
                "park swing state")
    game = once(game,
        "\t\tif is_instance_valid(intro_can_root):\n\t\t\tintro_can_root.rotation.y = sin(ambient_clock * 0.45) * 0.035\n",
        "\t\tif is_instance_valid(intro_can_root):\n\t\t\tintro_can_root.rotation.y = sin(ambient_clock * 0.45) * 0.035\n\t\tif is_instance_valid(park_swing_root):\n\t\t\tpark_swing_root.rotation.x = sin(ambient_clock * 0.82 + 0.7) * 0.075\n",
        "park swing animation")

    game = once(game, "\tpark_camera = Camera3D.new()\n",
                "\t_build_park_dressing()\n\tpark_camera = Camera3D.new()\n",
                "park dressing call")

    method = '''
func _build_park_dressing() -> void:
\t# HOPPER_PARK_DRESSING_V1: separate outdoor set dressing, kept low-poly for mobile.
\tvar fence_mat := _park_material(Color("343b39"), 0.78, "steel")
\tvar worn_wood := _park_material(Color("514337"), 0.92, "wood")
\tvar faded_paint := _park_material(Color("77766d"), 0.86, "peeling_paint")
\tvar rust := _park_material(Color("70443a"), 0.82, "rust")
\tvar paper := _park_material(Color("c5b99d"), 0.96, "plaster")
\tvar lamp_glow := _park_material(Color("d4b77a"), 0.38, "paint")

\t# Perimeter fencing with a deliberately open employee entrance.
\tfor x in [-15.5, -12.5, -9.5, -6.5, -3.5, 3.5, 6.5, 9.5, 12.5, 15.5]:
\t\t_park_box(park_root, Vector3(0.10, 1.45, 0.10), Vector3(x, 0.72, 11.6), fence_mat)
\t\t_park_box(park_root, Vector3(0.10, 1.45, 0.10), Vector3(x, 0.72, -15.0), fence_mat)
\tfor z in [-12.0, -8.0, -4.0, 0.0, 4.0, 8.0]:
\t\t_park_box(park_root, Vector3(0.10, 1.45, 0.10), Vector3(-15.5, 0.72, z), fence_mat)
\t\t_park_box(park_root, Vector3(0.10, 1.45, 0.10), Vector3(15.5, 0.72, z), fence_mat)
\tfor z in [-15.0, 11.6]:
\t\t_park_box(park_root, Vector3(31.0, 0.09, 0.08), Vector3(0, 1.15, z), fence_mat)
\t\t_park_box(park_root, Vector3(31.0, 0.09, 0.08), Vector3(0, 0.42, z), fence_mat)
\tfor x in [-15.5, 15.5]:
\t\t_park_box(park_root, Vector3(0.08, 0.09, 27.0), Vector3(x, 1.15, -1.7), fence_mat)
\t\t_park_box(park_root, Vector3(0.08, 0.09, 27.0), Vector3(x, 0.42, -1.7), fence_mat)

\t# Employee entrance sign with aged enamel and warm reflective lettering.
\t_park_box(park_root, Vector3(3.2, 0.10, 0.16), Vector3(0, 2.45, 11.4), fence_mat)
\t_park_box(park_root, Vector3(2.9, 0.82, 0.10), Vector3(0, 2.00, 11.38), worn_wood)
\tvar gate_label := Label3D.new()
\tgate_label.text = "ПАРК СОТРУДНИКОВ\\nHOPPER"
\tgate_label.position = Vector3(0, 2.05, 11.30)
\tgate_label.font_size = 34
\tgate_label.modulate = Color("d7c59f")
\tgate_label.outline_size = 4
\tgate_label.outline_modulate = Color("1b2323")
\tpark_root.add_child(gate_label)

\t# Old playground swing: moving seat, two hanging chains and weathered A-frame.
\tfor side in [-1.0, 1.0]:
\t\tvar leg := _park_box(park_root, Vector3(0.13, 3.0, 0.13), Vector3(8.0 + side * 1.35, 1.48, 1.5), fence_mat)
\t\tleg.rotation.z = side * -0.22
\t_park_box(park_root, Vector3(3.25, 0.16, 0.18), Vector3(8.0, 2.92, 1.5), rust)
\tpark_swing_root = Node3D.new()
\tpark_swing_root.position = Vector3(8.0, 2.72, 1.5)
\tpark_root.add_child(park_swing_root)
\tfor side in [-0.38, 0.38]:
\t\tvar chain := _park_cylinder(park_swing_root, 0.018, 1.42, Vector3(side, -0.72, 0), fence_mat)
\t\tchain.rotation.z = PI * 0.5
\t_park_box(park_swing_root, Vector3(0.92, 0.12, 0.42), Vector3(0, -1.48, 0), worn_wood)
\t_park_box(park_swing_root, Vector3(0.08, 0.36, 0.42), Vector3(-0.42, -1.26, 0), rust)
\t_park_box(park_swing_root, Vector3(0.08, 0.36, 0.42), Vector3(0.42, -1.26, 0), rust)

\t# Second bench, litter bin and cracked path lights.
\t_park_box(park_root, Vector3(2.25, 0.12, 0.48), Vector3(-10.0, 0.62, 2.8), worn_wood)
\t_park_box(park_root, Vector3(2.25, 0.13, 0.16), Vector3(-10.0, 1.02, 3.0), worn_wood)
\tfor x in [-10.8, -9.2]:
\t\t_park_box(park_root, Vector3(0.12, 0.72, 0.12), Vector3(x, 0.34, 2.8), fence_mat)
\t_park_cylinder(park_root, 0.25, 0.72, Vector3(3.6, 0.36, 6.1), rust)
\t_park_cylinder(park_root, 0.27, 0.06, Vector3(3.6, 0.75, 6.1), fence_mat)
\tfor x in [-2.4, 2.4]:
\t\t_park_cylinder(park_root, 0.045, 1.4, Vector3(x, 0.70, 8.2), fence_mat)
\t\t_park_box(park_root, Vector3(0.34, 0.08, 0.24), Vector3(x, 1.42, 8.2), lamp_glow)

\t# Fallen leaves, paper scraps and an abandoned toy near the fence.
\tfor i in range(9):
\t\tvar leaf := _park_box(park_root, Vector3(0.18, 0.018, 0.08), Vector3(-13.0 + float(i) * 0.74, 0.02, 5.2 + sin(float(i)) * 0.6), rust)
\t\tleaf.rotation.y = float(i) * 0.63
\tfor i in range(4):
\t\tvar scrap := _park_box(park_root, Vector3(0.22, 0.012, 0.16), Vector3(5.2 + float(i) * 0.52, 0.025, -8.2 + cos(float(i)) * 0.35), paper)
\t\tscrap.rotation.y = float(i) * 0.8
\t_park_cylinder(park_root, 0.12, 0.28, Vector3(-12.2, 0.14, -5.2), faded_paint)
\t_park_box(park_root, Vector3(0.22, 0.06, 0.08), Vector3(-12.2, 0.29, -5.2), rust)
'''
    anchor = "\nfunc _show_main_menu() -> void:\n"
    if game.count(anchor) != 1:
        raise SystemExit("Could not locate main-menu function for park helper insertion")
    game = game.replace(anchor, "\n" + method + anchor, 1)
    game_path.write_text(game, encoding="utf-8")
    print("Added park perimeter, entrance sign, animated swing, benches, path lights and litter.")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: pererabotka_park_dressing.py PROJECT_DIR")
    apply(Path(sys.argv[1]))
