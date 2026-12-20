from pathlib import Path
import re, sys

root = Path(sys.argv[1])
game_path = root / "scripts" / "game.gd"
if not game_path.exists():
    raise SystemExit("Architecture pass: scripts/game.gd is missing.")
s = game_path.read_text(encoding="utf-8")
sentinel = "HOPPER_ARCHITECTURE_FINISH_V1"
if sentinel in s:
    print("Architecture finish already applied.")
    raise SystemExit(0)

def replace_function_body(source, name, body):
    match = re.search(r"(?m)^func " + re.escape(name) + r"\([^\n]*\)(?:\s*->\s*[^\n]+)?:\n", source)
    if not match:
        raise SystemExit("Architecture pass: function " + name + " was not found.")
    next_match = re.search(r"(?m)^func ", source[match.end():])
    end = match.end() + next_match.start() if next_match else len(source)
    return source[:match.end()] + body.rstrip() + "\n\n" + source[end:]

# Replace the floating white Label3D signs with physical, wall-mounted enamel plaques.
sign_match = re.search(r"(?m)^func _add_sign\(([^\n]*)\)(?:\s*->\s*[^\n]+)?:\n", s)
if sign_match:
    signature = sign_match.group(1)
    args = re.search(r"(\w+)\s*:\s*String\s*,\s*(\w+)\s*:\s*Vector3", signature)
    if not args:
        raise SystemExit("Architecture pass: unexpected _add_sign signature: " + signature)
    text_arg, pos_arg = args.group(1), args.group(2)
    sign_body = f'''\tvar plaque_root := Node3D.new()
\tplaque_root.name = "WallSign_" + str({text_arg}).replace(" ", "_")
\tplaque_root.position = {pos_arg}
\tplaque_root.position.y = maxf(plaque_root.position.y, 1.85)
\tvar target := Vector3(0.0, plaque_root.position.y, 0.0)
\tadd_child(plaque_root)
\tif Vector2(plaque_root.position.x, plaque_root.position.z).length() > 0.1:
\t\tplaque_root.look_at(target, Vector3.UP)
\tvar board := MeshInstance3D.new()
\tvar board_mesh := BoxMesh.new()
\tboard_mesh.size = Vector3(1.72, 0.48, 0.085)
\tboard.mesh = board_mesh
\tvar enamel := StandardMaterial3D.new()
\tenamel.albedo_color = Color("20292b")
\tenamel.metallic = 0.48
\tenamel.roughness = 0.38
\tenamel.cull_mode = BaseMaterial3D.CULL_DISABLED
\tboard.material_override = enamel
\tplaque_root.add_child(board)
\tvar inset := MeshInstance3D.new()
\tvar inset_mesh := BoxMesh.new()
\tinset_mesh.size = Vector3(1.58, 0.36, 0.012)
\tinset.position.z = -0.049
\tinset.mesh = inset_mesh
\tvar face := StandardMaterial3D.new()
\tface.albedo_color = Color("b8b19c")
\tface.roughness = 0.82
\tinset.material_override = face
\tplaque_root.add_child(inset)
\tvar stripe := MeshInstance3D.new()
\tvar stripe_mesh := BoxMesh.new()
\tstripe_mesh.size = Vector3(1.58, 0.045, 0.016)
\tstripe.position = Vector3(0, -0.145, -0.06)
\tstripe.mesh = stripe_mesh
\tvar accent := StandardMaterial3D.new()
\taccent.albedo_color = Color("a65a3e")
\taccent.metallic = 0.18
\tstripe.material_override = accent
\tplaque_root.add_child(stripe)
\tvar lettering := Label3D.new()
\tlettering.text = str({text_arg}).to_upper()
\tlettering.position = Vector3(0, 0.025, -0.065)
\tlettering.font_size = 34
\tlettering.pixel_size = 0.0045
\tlettering.modulate = Color("f0e8d4")
\tlettering.outline_size = 5
\tlettering.outline_modulate = Color("182022")
\tlettering.billboard = BaseMaterial3D.BILLBOARD_DISABLED
\tlettering.no_depth_test = false
\tlettering.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
\tlettering.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
\tplaque_root.add_child(lettering)
\tfor side in [-1.0, 1.0]:
\t\tvar screw := MeshInstance3D.new()
\t\tvar screw_mesh := SphereMesh.new()
\t\tscrew_mesh.radius = 0.025
\t\tscrew_mesh.height = 0.025
\t\tscrew.mesh = screw_mesh
\t\tscrew.position = Vector3(side * 0.77, 0.18, -0.062)
\t\tvar screw_mat := StandardMaterial3D.new()
\t\tscrew_mat.albedo_color = Color("c2a36e")
\t\tscrew_mat.metallic = 0.85
\t\tscrew.material_override = screw_mat
\t\tplaque_root.add_child(screw)
'''
    s = replace_function_body(s, "_add_sign", sign_body)
else:
    # The base project may not define a sign helper; provide one with the same call contract.
    sign_body = '''func _add_sign(label_text: String, sign_position: Vector3) -> void:
\tvar plaque_root := Node3D.new()
\tplaque_root.position = sign_position
\tadd_child(plaque_root)
\tplaque_root.look_at(Vector3(0, sign_position.y, 0), Vector3.UP)
\tvar board := MeshInstance3D.new()
\tvar board_mesh := BoxMesh.new()
\tboard_mesh.size = Vector3(1.72, 0.48, 0.085)
\tboard.mesh = board_mesh
\tboard.material_override = _mat(Color("20292b"), 0.38, 0.48)
\tplaque_root.add_child(board)
\tvar lettering := Label3D.new()
\tlettering.text = label_text.to_upper()
\tlettering.position.z = -0.055
\tlettering.font_size = 34
\tlettering.billboard = BaseMaterial3D.BILLBOARD_DISABLED
\tlettering.modulate = Color("f0e8d4")
\tlettering.outline_size = 5
\tlettering.outline_modulate = Color("182022")
\tplaque_root.add_child(lettering)

'''
    insert_at = s.find("\nfunc _mat(")
    if insert_at < 0:
        raise SystemExit("Architecture pass: no _mat insertion anchor.")
    s = s[:insert_at+1] + sign_body + s[insert_at+1:]


# Keep exactly one sign helper: the first definition is the original helper
# whose body was upgraded above. A legacy duplicate later in game.gd must go.
sign_functions = list(re.finditer(r"(?m)^func _add_sign\([^\n]*\)(?:\s*->\s*[^\n]+)?:\n", s))
for duplicate in reversed(sign_functions[1:]):
    following = re.search(r"(?m)^func ", s[duplicate.end():])
    if not following:
        raise SystemExit("Architecture pass: cannot safely find end of duplicate _add_sign.")
    end = duplicate.end() + following.start()
    s = s[:duplicate.start()] + s[end:]
if len(list(re.finditer(r"(?m)^func _add_sign\([^\n]*\)(?:\s*->\s*[^\n]+)?:", s))) != 1:
    raise SystemExit("Architecture pass: expected exactly one _add_sign after deduplication.")


helpers = r'''
# HOPPER_ARCHITECTURE_FINISH_V1
var architecture_doors: Dictionary = {}

func _architecture_static_box(parent: Node3D, size: Vector3, pos: Vector3, material: Material = null) -> StaticBody3D:
	var body := StaticBody3D.new()
	body.position = pos
	body.collision_layer = 1
	body.collision_mask = 1
	var collision := CollisionShape3D.new()
	var shape := BoxShape3D.new()
	shape.size = size
	collision.shape = shape
	body.add_child(collision)
	if material != null:
		var visual := MeshInstance3D.new()
		var mesh := BoxMesh.new()
		mesh.size = size
		visual.mesh = mesh
		visual.material_override = material
		body.add_child(visual)
	parent.add_child(body)
	return body

func _architecture_mesh_box(parent: Node3D, size: Vector3, pos: Vector3, material: Material) -> MeshInstance3D:
	var visual := MeshInstance3D.new()
	var mesh := BoxMesh.new()
	mesh.size = size
	visual.mesh = mesh
	visual.position = pos
	visual.material_override = material
	parent.add_child(visual)
	return visual

func _architecture_door(id: String, center: Vector3, width: float, height: float, axis: String, hinge_sign: float, prompt: String) -> void:
	var frame_mat := _mat(Color("333b3d"), 0.52, 0.55)
	var door_mat := _mat(Color("55534b"), 0.76, 0.28)
	var inset_mat := _mat(Color("252c2d"), 0.64, 0.42)
	var brass_mat := _mat(Color("a17b48"), 0.34, 0.78)
	var frame := Node3D.new()
	frame.name = "DoorFrame_" + id
	frame.position = center
	add_child(frame)
	var post_size := Vector3(0.20, height, 0.22) if axis == "x" else Vector3(0.22, height, 0.20)
	for side in [-1.0, 1.0]:
		var post_pos := Vector3(0, height * 0.5, side * width * 0.5) if axis == "x" else Vector3(side * width * 0.5, height * 0.5, 0)
		_architecture_mesh_box(frame, post_size, post_pos, frame_mat)
	var lintel_size := Vector3(0.22, 0.20, width + 0.20) if axis == "x" else Vector3(width + 0.20, 0.20, 0.22)
	_architecture_mesh_box(frame, lintel_size, Vector3(0, height + 0.10, 0), frame_mat)
	var pivot := Node3D.new()
	pivot.name = "DoorPivot_" + id
	if axis == "x":
		pivot.position = Vector3(0, 0, -hinge_sign * width * 0.5)
	else:
		pivot.position = Vector3(-hinge_sign * width * 0.5, 0, 0)
	frame.add_child(pivot)
	var leaf_size := Vector3(0.13, height - 0.12, width - 0.10) if axis == "x" else Vector3(width - 0.10, height - 0.12, 0.13)
	var leaf_pos := Vector3(0, height * 0.5, hinge_sign * (width - 0.10) * 0.5) if axis == "x" else Vector3(hinge_sign * (width - 0.10) * 0.5, height * 0.5, 0)
	var leaf_body := StaticBody3D.new()
	leaf_body.position = leaf_pos
	var leaf_collision := CollisionShape3D.new()
	var leaf_shape := BoxShape3D.new()
	leaf_shape.size = leaf_size
	leaf_collision.shape = leaf_shape
	leaf_body.add_child(leaf_collision)
	var leaf_visual := MeshInstance3D.new()
	var leaf_mesh := BoxMesh.new()
	leaf_mesh.size = leaf_size
	leaf_visual.mesh = leaf_mesh
	leaf_visual.material_override = door_mat
	leaf_body.add_child(leaf_visual)
	pivot.add_child(leaf_body)
	var panel_size := Vector3(0.025, height * 0.62, width * 0.58) if axis == "x" else Vector3(width * 0.58, height * 0.62, 0.025)
	var panel_pos := Vector3(-0.078, height * 0.54, leaf_pos.z) if axis == "x" else Vector3(leaf_pos.x, height * 0.54, -0.078)
	_architecture_mesh_box(leaf_body, panel_size, panel_pos - leaf_pos, inset_mat)
	var handle := MeshInstance3D.new()
	var handle_mesh := SphereMesh.new()
	handle_mesh.radius = 0.055
	handle_mesh.height = 0.11
	handle.mesh = handle_mesh
	handle.material_override = brass_mat
	handle.position = Vector3(-0.11, height * 0.48, leaf_pos.z + hinge_sign * 0.22) if axis == "x" else Vector3(leaf_pos.x + hinge_sign * 0.22, height * 0.48, -0.11)
	leaf_body.add_child(handle)
	var id_label := Label3D.new()
	id_label.text = "HOPPER  /  " + id.to_upper()
	id_label.position = Vector3(0, height + 0.35, -0.12) if axis == "x" else Vector3(0, height + 0.35, -0.12)
	id_label.font_size = 18
	id_label.modulate = Color("c8b99a")
	id_label.outline_size = 4
	id_label.outline_modulate = Color("171b1c")
	id_label.billboard = BaseMaterial3D.BILLBOARD_DISABLED
	frame.add_child(id_label)
	architecture_doors[id] = {"pivot": pivot, "angle": 0.0, "open": false, "target": 0.0, "sign": hinge_sign}
	var interaction_pos := center + (Vector3(0.0, 0.85, 1.35) if axis == "x" else Vector3(1.35, 0.85, 0.0))
	_add_interactable("door_" + id, prompt, interaction_pos, Color("b48b55"))

func _build_architecture_finish() -> void:
	if get_node_or_null("ArchitectureSafety") != null:
		return
	var safety := Node3D.new()
	safety.name = "ArchitectureSafety"
	add_child(safety)
	# Continuous collision floor under the entire expanded complex.
	_architecture_static_box(safety, Vector3(57.8, 0.42, 53.8), Vector3(0, -0.22, 0))
	# Hard perimeter barriers. The southern side has a real doorway, not an open fall-through edge.
	var wall_mat := _mat(Color("343b3c"), 0.86, 0.16)
	_architecture_static_box(safety, Vector3(0.55, 5.2, 53.8), Vector3(-28.72, 2.58, 0), wall_mat)
	_architecture_static_box(safety, Vector3(0.55, 5.2, 53.8), Vector3(28.72, 2.58, 0), wall_mat)
	_architecture_static_box(safety, Vector3(57.8, 5.2, 0.55), Vector3(0, 2.58, -26.72), wall_mat)
	_architecture_static_box(safety, Vector3(27.2, 5.2, 0.55), Vector3(-15.3, 2.58, 26.72), wall_mat)
	_architecture_static_box(safety, Vector3(27.2, 5.2, 0.55), Vector3(15.3, 2.58, 26.72), wall_mat)
	_architecture_static_box(safety, Vector3(3.4, 0.45, 0.55), Vector3(0, 5.15, 26.72), wall_mat)
	# Door frames and hinged, collidable leaves for the two wings and the exit vestibule.
	_architecture_door("east_wing", Vector3(18.0, 0.0, 0.0), 2.65, 2.65, "x", 1.0, "ОТКРЫТЬ ДВЕРЬ ВОСТОЧНОГО КРЫЛА")
	_architecture_door("west_wing", Vector3(-18.0, 0.0, 0.0), 2.65, 2.65, "x", -1.0, "ОТКРЫТЬ ДВЕРЬ ЗАПАДНОГО КРЫЛА")
	_architecture_door("main_exit", Vector3(0.0, 0.0, 26.72), 2.65, 2.65, "z", 1.0, "ОТКРЫТЬ ВЫХОД")
	# Physical wall plates and directional signs with typography fixed to the plaque.
	_add_sign("РАЗДЕВАЛКА  →", Vector3(23.5, 2.55, -10.8))
	_add_sign("ПРАЧЕЧНАЯ  →", Vector3(20.0, 2.55, -1.0))
	_add_sign("←  МЕДПУНКТ", Vector3(-23.0, 2.55, -10.8))
	_add_sign("МАСТЕРСКАЯ  →", Vector3(-24.0, 2.55, 10.8))
	_add_sign("HOPPER Inc.  /  ВЫХОД", Vector3(0.0, 2.55, 22.0))
	_add_sign("СЛУЖЕБНАЯ ЗОНА", Vector3(0.0, 2.55, -24.0))

func _toggle_architecture_door(id: String) -> void:
	if not architecture_doors.has(id):
		return
	var state: Dictionary = architecture_doors[id]
	state["open"] = not bool(state["open"])
	state["target"] = float(state["sign"]) * (PI * 0.48 if bool(state["open"]) else 0.0)
	architecture_doors[id] = state

func _update_architecture_doors(delta: float) -> void:
	for id in architecture_doors.keys():
		var state: Dictionary = architecture_doors[id]
		var pivot := state["pivot"] as Node3D
		if not is_instance_valid(pivot):
			continue
		var angle := float(state["angle"])
		angle = move_toward(angle, float(state["target"]), delta * 2.8)
		state["angle"] = angle
		pivot.rotation.y = angle
		architecture_doors[id] = state

'''
insert_at = s.find("\nfunc _mat(")
if insert_at < 0:
    raise SystemExit("Architecture pass: _mat insertion anchor missing.")
s = s[:insert_at+1] + helpers + s[insert_at+1:]

# Ensure architecture is built after the original environment and all expanded wing geometry.
m = re.search(r"(?m)^func _build_environment\(\) -> void:\n", s)
if not m:
    raise SystemExit("Architecture pass: _build_environment() was not found.")
next_func = re.search(r"(?m)^func ", s[m.end():])
end = m.end() + next_func.start() if next_func else len(s)
block = s[m.start():end]
if "_build_architecture_finish()" not in block:
    s = s[:end].rstrip() + "\n\t_build_architecture_finish()\n\n" + s[end:]

# Route the existing interaction button through door toggles before normal task handling.
try_match = re.search(r"(?m)^func try_interact\(\) -> void:\n", s)
if not try_match:
    raise SystemExit("Architecture pass: try_interact() was not found.")
door_dispatch = '''\tvar architecture_target = _get_interactable()
\tif architecture_target != null:
\t\tvar architecture_action := str(architecture_target.action_id)
\t\tif architecture_action.begins_with("door_"):
\t\t\t_toggle_architecture_door(architecture_action.trim_prefix("door_"))
\t\t\treturn
'''
s = s[:try_match.end()] + door_dispatch + s[try_match.end():]

# Keep door leaves animated by the existing game loop.
process_match = re.search(r"(?m)^func _process\(delta: float\) -> void:\n", s)
if not process_match:
    raise SystemExit("Architecture pass: _process(delta) was not found.")
s = s[:process_match.end()] + "\t_update_architecture_doors(delta)\n" + s[process_match.end():]

game_path.write_text(s, encoding="utf-8")
print("Applied physical plaque signs, three hinged doors, continuous floor collision and perimeter safety walls.")
