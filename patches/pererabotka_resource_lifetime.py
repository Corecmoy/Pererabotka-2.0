from pathlib import Path
import re
import sys

root = Path(sys.argv[1])
game_path = root / "scripts" / "game.gd"
game = game_path.read_text(encoding="utf-8")

# Match declarations with optional initializers/type annotations so earlier
# compatible source variants do not fail on harmless formatting differences.
if "var mirror_surface: MeshInstance3D" not in game:
    patterns = [
        r"(?m)^var mirror_viewport\s*:\s*SubViewport\s*(?:=.*)?$",
        r"(?m)^var mirror_viewport\s*:=\s*SubViewport\.new\(\)\s*$",
    ]
    match = next((re.search(p, game) for p in patterns if re.search(p, game)), None)
    if not match:
        raise SystemExit("Cannot locate mirror_viewport declaration safely.")
    game = game[:match.end()] + "\nvar mirror_surface: MeshInstance3D" + game[match.end():]

if "mirror_surface = mirror_mesh" not in game:
    match = re.search(r"(?m)^(\s*)var mirror_mesh\s*:=\s*MeshInstance3D\.new\(\)\s*$", game)
    if not match:
        raise SystemExit("Cannot locate mirror mesh creation safely.")
    indent = match.group(1)
    game = game[:match.end()] + "\n" + indent + "mirror_surface = mirror_mesh" + game[match.end():]

if "var mirror_material: StandardMaterial3D" not in game:
    game = game.replace(
        "var mirror_surface: MeshInstance3D",
        "var mirror_surface: MeshInstance3D\nvar mirror_material: StandardMaterial3D",
        1
    )

if "mirror_material = glass" not in game:
    match = re.search(r"(?m)^(\s*)var glass := StandardMaterial3D\.new\(\)\s*$", game)
    if not match:
        raise SystemExit("Cannot locate mirror material creation safely.")
    indent = match.group(1)
    game = game[:match.end()] + "\n" + indent + "mirror_material = glass" + game[match.end():]

cleanup = """\tif is_instance_valid(mirror_viewport):
\t\tmirror_viewport.render_target_update_mode = SubViewport.UPDATE_DISABLED
\t\tif is_instance_valid(mirror_surface):
\t\t\tmirror_surface.material_override = null
\t\tif is_instance_valid(mirror_material):
\t\t\tmirror_material.albedo_texture = null
\t\tmirror_viewport.world_3d = null
"""
if "mirror_viewport.world_3d = null" not in game:
    match = re.search(r"(?m)^func _exit_tree\s*\([^)]*\)(?:\s*->\s*[^:]+)?\s*:\s*$", game)
    if match:
        game = game[:match.end()] + "\n" + cleanup + game[match.end():]
    else:
        game = game.rstrip() + "\n\nfunc _exit_tree() -> void:\n" + cleanup

old = "\t\tambient_player.finished.connect(func(): ambient_player.play())"
new = "\t\tambient_player.finished.connect(_on_ambient_finished)"
if new not in game:
    if old not in game:
        raise SystemExit("Cannot locate ambient-player finished callback.")
    game = game.replace(old, new, 1)

if "func _on_ambient_finished() -> void:" not in game:
    handler = """func _on_ambient_finished() -> void:
\tif is_instance_valid(ambient_player) and ambient_player.stream != null and not is_queued_for_deletion():
\t\tambient_player.play()


"""
    # Append at file end: a top-level function is valid regardless of helper ordering.
    game = game.rstrip() + "\n\n" + handler

game_path.write_text(game, encoding="utf-8")

validator_path = root / "tools" / "validate_project.py"
validator = validator_path.read_text(encoding="utf-8")
marker = "# PERERABOTKA_RESOURCE_LIFETIME_VALIDATION"
if marker not in validator:
    validator += """

# PERERABOTKA_RESOURCE_LIFETIME_VALIDATION
require('var mirror_surface: MeshInstance3D' in game, 'Mirror surface must be tracked for shutdown cleanup')
require('var mirror_material: StandardMaterial3D' in game, 'Mirror material must be tracked for shutdown cleanup')
require('mirror_surface.material_override = null' in game, 'Mirror SubViewportTexture cycle must be broken before shutdown')
require('mirror_material.albedo_texture = null' in game, 'Mirror render texture must be released before shutdown')
require('ambient_player.finished.connect(_on_ambient_finished)' in game, 'Ambient loop must use a named signal handler')
require('func _on_ambient_finished() -> void:' in game, 'Ambient audio loop handler is missing')
"""
    validator_path.write_text(validator, encoding="utf-8")

print("Applied idempotent mirror viewport cleanup and named ambient-audio callback.")
