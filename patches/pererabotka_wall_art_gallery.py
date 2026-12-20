#!/usr/bin/env python3
"""Mount original HOPPER SVG campaign, safety, park and shift posters in the facility."""
from pathlib import Path
import shutil
import sys


def apply(root: Path) -> None:
    game_path = root / "scripts/game.gd"
    if not game_path.exists():
        raise SystemExit("scripts/game.gd is missing")
    game = game_path.read_text(encoding="utf-8")
    if "HOPPER_WALL_ART_GALLERY_V1" in game:
        print("Wall-art gallery already applied.")
        return
    assets = [
        "art/posters/hopper_recruitment.svg",
        "art/posters/safety_404.svg",
        "art/posters/employee_park.svg",
        "art/posters/shift_roster.svg",
        "art/posters/employee_of_month.svg",
    ]
    repository_assets = Path(__file__).resolve().parents[1] / "art" / "posters"
    project_assets = root / "art" / "posters"
    project_assets.mkdir(parents=True, exist_ok=True)
    missing = [Path(p).name for p in assets if not (repository_assets / Path(p).name).is_file()]
    if missing:
        raise SystemExit("Missing original poster assets in repository: " + ", ".join(missing))
    for relative in assets:
        source_asset = repository_assets / Path(relative).name
        target_asset = project_assets / Path(relative).name
        shutil.copy2(source_asset, target_asset)

    call = "\t_build_expanded_wings()\n"
    if game.count(call) != 1:
        raise SystemExit("Could not locate unique expanded-wings build call")
    game = game.replace(call, call + "\t_build_wall_art_gallery()\n", 1)

    method = '''
func _build_wall_art_gallery() -> void:
\t# HOPPER_WALL_ART_GALLERY_V1: original in-world campaign and warning artwork.
\tvar frame_mat := _mat(Color("30383a"), 0.48, 0.58)
\tvar screw_mat := _mat(Color("9a8b70"), 0.34, 0.72)
\tvar posters := [
\t\t{"path":"res://art/posters/hopper_recruitment.svg", "position":Vector3(-3.35, 1.88, -22.78), "yaw":0.0},
\t\t{"path":"res://art/posters/safety_404.svg", "position":Vector3(3.35, 1.88, -22.78), "yaw":0.0},
\t\t{"path":"res://art/posters/employee_park.svg", "position":Vector3(0.0, 1.88, -8.86), "yaw":0.0},
\t\t{"path":"res://art/posters/shift_roster.svg", "position":Vector3(28.55, 1.88, 0.0), "yaw":-PI * 0.5},
\t\t{"path":"res://art/posters/employee_of_month.svg", "position":Vector3(-28.55, 1.88, 0.0), "yaw":PI * 0.5}
\t]
\tfor data in posters:
\t\tvar mount := Node3D.new()
\t\tmount.position = data["position"]
\t\tmount.rotation.y = float(data["yaw"])
\t\tadd_child(mount)
\t\t_box_mesh(mount, Vector3(1.48, 1.98, 0.09), Vector3(0, 0, -0.06), frame_mat, false)
\t\tvar image := MeshInstance3D.new()
\t\tvar quad := QuadMesh.new()
\t\tquad.size = Vector2(1.30, 1.80)
\t\timage.mesh = quad
\t\tvar image_mat := StandardMaterial3D.new()
\t\timage_mat.albedo_texture = load(str(data["path"]))
\t\timage_mat.roughness = 0.82
\t\timage_mat.cull_mode = BaseMaterial3D.CULL_DISABLED
\t\timage.material_override = image_mat
\t\timage.position.z = 0.002
\t\tmount.add_child(image)
\t\tfor sx in [-0.66, 0.66]:
\t\t\tfor sy in [-0.90, 0.90]:
\t\t\t\tvar screw := MeshInstance3D.new()
\t\t\t\tvar screw_mesh := SphereMesh.new()
\t\t\t\tscrew_mesh.radius = 0.025
\t\t\t\tscrew.mesh = screw_mesh
\t\t\t\tscrew.position = Vector3(sx, sy, 0.015)
\t\t\t\tscrew.material_override = screw_mat
\t\t\t\tmount.add_child(screw)
\tprint("Mounted five original HOPPER wall posters and framed warning notices.")
'''
    anchor = "\nfunc _build_expanded_wings() -> void:\n"
    if game.count(anchor) != 1:
        raise SystemExit("Could not locate expanded-wings function for poster helper")
    game = game.replace(anchor, "\n" + method + anchor, 1)
    game_path.write_text(game, encoding="utf-8")
    print("Added original framed wall art to the north corridor, main hall and both wings.")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: pererabotka_wall_art_gallery.py PROJECT_DIR")
    apply(Path(sys.argv[1]))
