from pathlib import Path
import sys

root = Path(sys.argv[1])
path = root / "scripts" / "game.gd"
s = path.read_text(encoding="utf-8")

anchor = '''\tpark_root.name = "OpeningParkAndStore"
\tadd_child(park_root)
'''
replacement = '''\tpark_root.name = "OpeningParkAndStore"
\t# The opening park is a separate outdoor location, not office geometry.
\t# Keep its complete set and its child cameras far outside the HOPPER building.
\tpark_root.position = Vector3(0.0, 0.0, -200.0)
\tadd_child(park_root)
'''
if replacement not in s:
    if anchor not in s:
        raise SystemExit("Cinematic park root anchor not found; refusing unsafe relocation.")
    s = s.replace(anchor, replacement, 1)

# Explicitly document and enforce the two location states at the scene level.
begin = '''func _begin_game() -> void:
\tmenu_layer.visible = false
'''
if begin not in s:
    raise SystemExit("Game-start anchor not found.")
# Park cameras remain in the outdoor set; switching to the office must never leave
# an active outdoor camera behind.
s = s.replace(begin, '''func _begin_game() -> void:
\tmenu_layer.visible = false
\tpark_root.visible = true
''', 1)

transition = '''func _intro_accept_job() -> void:
\tpark_camera.current = false
\tshop_camera.current = false
\tplayer.visible = true
'''
replacement2 = '''func _intro_accept_job() -> void:
\tpark_camera.current = false
\tshop_camera.current = false
\tpark_root.visible = false
\tplayer.visible = true
'''
if transition not in s:
    raise SystemExit("Park-to-office transition anchor not found.")
s = s.replace(transition, replacement2, 1)

# The opening park is restored only when a new game is started, never during
# ordinary office gameplay or a night restart.
# Fail the build if the patch did not establish the required separation.
required = [
    "park_root.position = Vector3(0.0, 0.0, -200.0)",
    "park_root.visible = true",
    "park_root.visible = false",
]
for token in required:
    if token not in s:
        raise SystemExit("Park/office separation invariant missing: " + token)

path.write_text(s, encoding="utf-8")
print("Separated the outdoor park set from the HOPPER office in a separate outdoor world-space set, away from every office room and hid it after the job-offer transition.")
