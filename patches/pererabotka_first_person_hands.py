from pathlib import Path
import sys

root = Path(sys.argv[1])
player_path = root / "scripts/player.gd"
game_path = root / "scripts/game.gd"
p = player_path.read_text(encoding="utf-8")
g = game_path.read_text(encoding="utf-8")

if "var viewmodel_root: Node3D" not in p:
    p = p.replace("var game: Variant\n", "var game: Variant\nvar viewmodel_root: Node3D\nvar left_arm: MeshInstance3D\nvar right_arm: MeshInstance3D\nvar flashlight_model: Node3D\nvar viewmodel_clock := 0.0\n", 1)
    p = p.replace("\tflashlight.visible = false\n\tInput.mouse_mode", "\tflashlight.visible = false\n\t_build_viewmodel()\n\tInput.mouse_mode", 1)
    anchor = "\nfunc _unhandled_input(event: InputEvent) -> void:\n"
    funcs = r'''
func _build_viewmodel() -> void:
	viewmodel_root = Node3D.new()
	viewmodel_root.position = Vector3.ZERO
	camera.add_child(viewmodel_root)
	var sleeve_mat := StandardMaterial3D.new()
	sleeve_mat.albedo_color = Color("252a2b")
	sleeve_mat.roughness = 0.92
	var cuff_mat := StandardMaterial3D.new()
	cuff_mat.albedo_color = Color("71634f")
	cuff_mat.roughness = 0.82
	var hand_mat := StandardMaterial3D.new()
	hand_mat.albedo_color = Color("b18c70")
	hand_mat.roughness = 0.9
	for side in [-1.0, 1.0]:
		var arm_mesh := CapsuleMesh.new()
		arm_mesh.radius = 0.085
		arm_mesh.height = 0.48
		var arm := MeshInstance3D.new()
		arm.mesh = arm_mesh
		arm.material_override = sleeve_mat
		arm.position = Vector3(side * 0.34, -0.48, -0.62)
		arm.rotation_degrees = Vector3(18, 0, side * -22)
		viewmodel_root.add_child(arm)
		if side < 0:
			left_arm = arm
		else:
			right_arm = arm
		var cuff := MeshInstance3D.new()
		var cuff_mesh := CylinderMesh.new()
		cuff_mesh.top_radius = 0.09
		cuff_mesh.bottom_radius = 0.09
		cuff_mesh.height = 0.09
		cuff.mesh = cuff_mesh
		cuff.material_override = cuff_mat
		cuff.position = Vector3(side * 0.34, -0.31, -0.72)
		cuff.rotation_degrees.x = 78
		viewmodel_root.add_child(cuff)
		var hand := MeshInstance3D.new()
		var hand_mesh := SphereMesh.new()
		hand_mesh.radius = 0.105
		hand_mesh.height = 0.16
		hand.mesh = hand_mesh
		hand.material_override = hand_mat
		hand.position = Vector3(side * 0.34, -0.30, -0.83)
		hand.scale = Vector3(1.0, 0.75, 1.25)
		viewmodel_root.add_child(hand)

	# Original handheld inspection flashlight, separate from the actual light source.
	flashlight_model = Node3D.new()
	flashlight_model.position = Vector3(0.34, -0.30, -0.93)
	flashlight_model.rotation_degrees = Vector3(82, 0, -8)
	viewmodel_root.add_child(flashlight_model)
	var barrel := MeshInstance3D.new()
	var barrel_mesh := CylinderMesh.new()
	barrel_mesh.top_radius = 0.052
	barrel_mesh.bottom_radius = 0.072
	barrel_mesh.height = 0.38
	barrel.mesh = barrel_mesh
	barrel.material_override = cuff_mat
	flashlight_model.add_child(barrel)
	var lens := MeshInstance3D.new()
	var lens_mesh := SphereMesh.new()
	lens_mesh.radius = 0.054
	lens_mesh.height = 0.035
	lens.mesh = lens_mesh
	var lens_mat := StandardMaterial3D.new()
	lens_mat.albedo_color = Color("d8d1b3")
	lens_mat.emission_enabled = true
	lens_mat.emission = Color("9b9270")
	lens.material_override = lens_mat
	lens.position.z = -0.19
	flashlight_model.add_child(lens)
	flashlight_model.visible = false

func set_flashlight_visual(enabled: bool) -> void:
	if flashlight_model != null:
		flashlight_model.visible = enabled

func _process(delta: float) -> void:
	if viewmodel_root == null:
		return
	viewmodel_clock += delta
	var moving := Vector2(velocity.x, velocity.z).length() > 0.15 and not controls_locked
	var amount := 1.0 if moving else 0.22
	viewmodel_root.position.y = sin(viewmodel_clock * 9.0) * 0.012 * amount
	viewmodel_root.position.x = cos(viewmodel_clock * 4.5) * 0.008 * amount
	if left_arm != null:
		left_arm.rotation.z = deg_to_rad(-22) + sin(viewmodel_clock * 8.0) * 0.035 * amount
	if right_arm != null:
		right_arm.rotation.z = deg_to_rad(22) + sin(viewmodel_clock * 8.0 + PI) * 0.035 * amount
	if flashlight_model != null and flashlight_on:
		flashlight_model.rotation.z = deg_to_rad(-8) + sin(viewmodel_clock * 2.0) * 0.025
'''
    if anchor not in p:
        raise SystemExit("Player input function insertion point not found.")
    p = p.replace(anchor, "\n" + funcs + anchor, 1)

# Keep the visual flashlight model in sync with the real SpotLight.
needle = '''\tplayer.flashlight.visible = player.flashlight_on
\tif player.flashlight_on:
'''
replacement = '''\tplayer.flashlight.visible = player.flashlight_on
\tplayer.set_flashlight_visual(player.flashlight_on)
\tif player.flashlight_on:
'''
if needle not in g:
    raise SystemExit("Flashlight toggle hook not found.")
g = g.replace(needle, replacement, 1)

# Ensure the hand-held prop is hidden at the beginning of each shift and on death.
g = g.replace("\tplayer.flashlight.visible = false\n", "\tplayer.flashlight.visible = false\n\tplayer.set_flashlight_visual(false)\n")
player_path.write_text(p, encoding="utf-8")
game_path.write_text(g, encoding="utf-8")
print("Added original first-person hands, sleeves, animated flashlight prop and movement sway.")
