from pathlib import Path
import sys

root = Path(sys.argv[1])
player_path = root / "scripts/player.gd"
game_path = root / "scripts/game.gd"
p = player_path.read_text(encoding="utf-8")
g = game_path.read_text(encoding="utf-8")

# ---------- First-person body, legs and wrist chronometer ----------
if "var body_torso: MeshInstance3D" not in p:
    p = p.replace("var viewmodel_clock := 0.0\n", """var viewmodel_clock := 0.0
var body_torso: MeshInstance3D
var watch_root: Node3D
var watch_label: Label3D
var watch_inspecting := false
""", 1)
    p = p.replace("\tcamera.current = true\n", "\tcamera.current = true\n\tcamera.cull_mask = 5 # World + first-person equipment; body torso stays mirror-only.\n", 1)
    p = p.replace("\t_build_viewmodel()\n", "\t_build_player_body()\n\t_build_viewmodel()\n", 1)

    body_func = r'''
func _body_part(mesh: Mesh, pos: Vector3, material: Material, layer := 2) -> MeshInstance3D:
	var part := MeshInstance3D.new()
	part.mesh = mesh
	part.position = pos
	part.material_override = material
	part.layers = layer
	part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	add_child(part)
	return part

func _build_player_body() -> void:
	var jacket := StandardMaterial3D.new()
	jacket.albedo_color = Color("292f31")
	jacket.roughness = 0.94
	var shirt := StandardMaterial3D.new()
	shirt.albedo_color = Color("5b5145")
	shirt.roughness = 0.95
	var trousers := StandardMaterial3D.new()
	trousers.albedo_color = Color("20282b")
	trousers.roughness = 0.98
	var skin := StandardMaterial3D.new()
	skin.albedo_color = Color("a98269")
	skin.roughness = 0.92
	var shoe_mat := StandardMaterial3D.new()
	shoe_mat.albedo_color = Color("171b1d")
	shoe_mat.roughness = 0.9

	var torso_mesh := CapsuleMesh.new()
	torso_mesh.radius = 0.27
	torso_mesh.height = 0.82
	body_torso = _body_part(torso_mesh, Vector3(0, 1.02, 0.035), jacket, 2)
	var chest := BoxMesh.new()
	chest.size = Vector3(0.43, 0.42, 0.18)
	_body_part(chest, Vector3(0, 1.12, -0.16), shirt, 2)
	var neck := CylinderMesh.new()
	neck.top_radius = 0.105
	neck.bottom_radius = 0.12
	neck.height = 0.18
	_body_part(neck, Vector3(0, 1.53, 0.0), skin, 2)
	var head := SphereMesh.new()
	head.radius = 0.17
	head.height = 0.36
	_body_part(head, Vector3(0, 1.73, 0.015), skin, 2)
	var hair := SphereMesh.new()
	hair.radius = 0.178
	hair.height = 0.18
	_body_part(hair, Vector3(0, 1.84, 0.025), jacket, 2)

	# Legs and shoes stay in the first-person camera layer so looking down reveals them.
	for side in [-1.0, 1.0]:
		var leg_mesh := CapsuleMesh.new()
		leg_mesh.radius = 0.115
		leg_mesh.height = 0.72
		_body_part(leg_mesh, Vector3(side * 0.145, 0.48, 0.015), trousers, 1)
		var shoe := BoxMesh.new()
		shoe.size = Vector3(0.22, 0.12, 0.34)
		_body_part(shoe, Vector3(side * 0.145, 0.105, -0.065), shoe_mat, 1)
'''
    anchor = "\nfunc _build_viewmodel() -> void:\n"
    if anchor not in p:
        raise SystemExit("Player viewmodel insertion point missing.")
    p = p.replace(anchor, "\n" + body_func + anchor, 1)

    # Keep viewmodel meshes on layer 3; camera sees them, mirror camera does not.
    p = p.replace("\t\tarm.mesh = arm_mesh\n", "\t\tarm.mesh = arm_mesh\n\t\tarm.layers = 4\n", 1)
    p = p.replace("\t\tcuff.mesh = cuff_mesh\n", "\t\tcuff.mesh = cuff_mesh\n\t\tcuff.layers = 4\n", 1)
    p = p.replace("\t\thand.mesh = hand_mesh\n", "\t\thand.mesh = hand_mesh\n\t\thand.layers = 4\n", 1)
    p = p.replace("\tbarrel.mesh = barrel_mesh\n", "\tbarrel.mesh = barrel_mesh\n\tbarrel.layers = 4\n", 1)
    p = p.replace("\tlens.mesh = lens_mesh\n", "\tlens.mesh = lens_mesh\n\tlens.layers = 4\n", 1)

    watch_func = r'''
	# Original HOPPER wrist chronometer: raised on demand, with a live six-hour shift display.
	watch_root = Node3D.new()
	watch_root.position = Vector3(-0.34, -0.34, -0.82)
	viewmodel_root.add_child(watch_root)
	var strap_mat := StandardMaterial3D.new()
	strap_mat.albedo_color = Color("292d2e")
	strap_mat.roughness = 0.78
	var case_mat := StandardMaterial3D.new()
	case_mat.albedo_color = Color("73766e")
	case_mat.metallic = 0.72
	case_mat.roughness = 0.28
	var screen_mat := StandardMaterial3D.new()
	screen_mat.albedo_color = Color("101b1c")
	screen_mat.emission_enabled = true
	screen_mat.emission = Color("173a37")
	var strap := BoxMesh.new()
	strap.size = Vector3(0.19, 0.065, 0.30)
	var strap_node := MeshInstance3D.new()
	strap_node.mesh = strap
	strap_node.material_override = strap_mat
	strap_node.layers = 4
	watch_root.add_child(strap_node)
	var case_mesh := BoxMesh.new()
	case_mesh.size = Vector3(0.235, 0.18, 0.075)
	var case_node := MeshInstance3D.new()
	case_node.mesh = case_mesh
	case_node.material_override = case_mat
	case_node.position.z = 0.045
	case_node.layers = 4
	watch_root.add_child(case_node)
	var face_mesh := BoxMesh.new()
	face_mesh.size = Vector3(0.195, 0.135, 0.012)
	var face_node := MeshInstance3D.new()
	face_node.mesh = face_mesh
	face_node.material_override = screen_mat
	face_node.position.z = 0.09
	face_node.layers = 4
	watch_root.add_child(face_node)
	watch_label = Label3D.new()
	watch_label.text = "00:00"
	watch_label.font_size = 48
	watch_label.pixel_size = 0.00072
	watch_label.position = Vector3(0, -0.012, 0.099)
	watch_label.modulate = Color("b9e2c5")
	watch_label.outline_size = 3
	watch_label.outline_modulate = Color("07110f")
	watch_label.layers = 4
	watch_root.add_child(watch_label)
	watch_root.rotation_degrees = Vector3(-8, 0, -12)
'''
    marker = "\tflashlight_model.visible = false\n"
    if marker not in p:
        raise SystemExit("Flashlight viewmodel completion marker missing.")
    p = p.replace(marker, marker + watch_func, 1)

    # Add watch glance animation and public time setter.
    process_anchor = "\nfunc _unhandled_input(event: InputEvent) -> void:\n"
    process_func = r'''
func set_watch_time(value: String) -> void:
	if watch_label != null:
		watch_label.text = value

func toggle_watch_inspection() -> void:
	watch_inspecting = not watch_inspecting

'''
    if process_anchor not in p:
        raise SystemExit("Player input function missing for watch methods.")
    p = p.replace(process_anchor, "\n" + process_func + process_anchor, 1)

    p = p.replace("\tif event.is_action_pressed(\"ui_cancel\"):\n", """\tif event is InputEventKey and event.pressed and not event.echo and event.keycode == KEY_R:
		toggle_watch_inspection()
		return
	if event.is_action_pressed("ui_cancel"):
""", 1)
    p = p.replace("""\tif flashlight_model != null and flashlight_on:
\t\tflashlight_model.rotation.z = deg_to_rad(-8) + sin(viewmodel_clock * 2.0) * 0.025
""", """\tif flashlight_model != null and flashlight_on:
		flashlight_model.rotation.z = deg_to_rad(-8) + sin(viewmodel_clock * 2.0) * 0.025
	if watch_root != null:
		var target_pos := Vector3(-0.34, -0.34, -0.82)
		var target_rot := Vector3(-8, 0, -12)
		if watch_inspecting:
			target_pos = Vector3(-0.20, -0.16, -0.56)
			target_rot = Vector3(-18, 0, -5)
		watch_root.position = watch_root.position.lerp(target_pos, minf(1.0, delta * 8.0))
		watch_root.rotation_degrees = watch_root.rotation_degrees.lerp(target_rot, minf(1.0, delta * 8.0))
""", 1)

# ---------- Real-time restroom mirror ----------
if "func _create_restroom_mirror() -> void:" not in g:
    g = g.replace("var restroom_drip_clock := 0.0\n", """var restroom_drip_clock := 0.0
var mirror_viewport: SubViewport
var mirror_camera: Camera3D
var mirror_plane_z := 6.325
var inventory_items: Array[String] = ["ФОНАРЬ", "ПРОПУСК №13", "СЛУЖЕБНЫЙ ЖУРНАЛ"]
var inventory_panel: Panel
var inventory_text: Label
""", 1)

    old_mirror = '\t_box_mesh(self, Vector3(5.8, 1.08, 0.08), Vector3(13.0, 2.15, 6.38), mirror, false)'
    if old_mirror not in g:
        raise SystemExit("Restroom mirror surface source line missing.")
    g = g.replace(old_mirror, "\t_create_restroom_mirror()", 1)
    g = g.replace("Vector3(11.45 + i * 0.28, 2.12, 6.31)", "Vector3(11.45 + i * 0.28, 2.12, 6.345)", 1)
    g = g.replace("Vector3(15.35, 2.68, 6.31)", "Vector3(15.35, 2.68, 6.345)", 1)

    mirror_func = r'''
func _create_restroom_mirror() -> void:
	mirror_viewport = SubViewport.new()
	mirror_viewport.size = Vector2i(640, 320)
	mirror_viewport.transparent_bg = false
	mirror_viewport.render_target_update_mode = SubViewport.UPDATE_DISABLED
	mirror_viewport.world_3d = get_world_3d()
	add_child(mirror_viewport)
	mirror_camera = Camera3D.new()
	mirror_camera.fov = 58.0
	mirror_camera.cull_mask = 3 # World and reflected player body; excludes the mirror surface and viewmodel.
	mirror_viewport.add_child(mirror_camera)
	mirror_camera.current = true
	var mirror_mesh := MeshInstance3D.new()
	var quad := QuadMesh.new()
	quad.size = Vector2(5.8, 1.08)
	mirror_mesh.mesh = quad
	mirror_mesh.position = Vector3(13.0, 2.15, mirror_plane_z)
	mirror_mesh.layers = 4
	var glass := StandardMaterial3D.new()
	glass.albedo_texture = mirror_viewport.get_texture()
	glass.metallic = 0.58
	glass.roughness = 0.12
	glass.cull_mode = BaseMaterial3D.CULL_DISABLED
	mirror_mesh.material_override = glass
	add_child(mirror_mesh)

func _update_restroom_mirror() -> void:
	if mirror_viewport == null or mirror_camera == null or player == null:
		return
	var inside_restroom := player.global_position.x > 8.0 and player.global_position.x < 17.0 and player.global_position.z > 6.0 and player.global_position.z < 14.0
	if not inside_restroom:
		mirror_viewport.render_target_update_mode = SubViewport.UPDATE_DISABLED
		return
	mirror_viewport.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	var source_camera := player.camera
	mirror_camera.global_position = Vector3(source_camera.global_position.x, source_camera.global_position.y, 2.0 * mirror_plane_z - source_camera.global_position.z)
	mirror_camera.global_rotation = Vector3(source_camera.global_rotation.x, PI - player.global_rotation.y, source_camera.global_rotation.z)
	mirror_camera.fov = source_camera.fov
'''
    anchor = "\nfunc _build_restroom() -> void:\n"
    if anchor not in g:
        raise SystemExit("Restroom function insertion point missing.")
    g = g.replace(anchor, "\n" + mirror_func + anchor, 1)

# ---------- Inventory UI and actual found items ----------
if "func _build_inventory_ui(parent: Control) -> void:" not in g:
    g = g.replace("\t_build_mobile_controls(hud)\n", "\t_build_mobile_controls(hud)\n\t_build_inventory_ui(hud)\n", 1)
    inventory_func = r'''
func _build_inventory_ui(parent: Control) -> void:
	var inventory_button := _button(parent, "ИНВЕНТАРЬ", Vector2(18, 108), Vector2(148, 42))
	inventory_button.add_theme_font_size_override("font_size", 15)
	inventory_button.pressed.connect(_toggle_inventory)
	var watch_button := _button(parent, "ЧАСЫ  [R]", Vector2(174, 108), Vector2(132, 42))
	watch_button.add_theme_font_size_override("font_size", 15)
	watch_button.pressed.connect(func(): player.toggle_watch_inspection())
	inventory_panel = Panel.new()
	inventory_panel.anchor_left = 0.5
	inventory_panel.anchor_right = 0.5
	inventory_panel.anchor_top = 0.5
	inventory_panel.anchor_bottom = 0.5
	inventory_panel.position = Vector2(-210, -220)
	inventory_panel.size = Vector2(420, 440)
	inventory_panel.z_index = 30
	inventory_panel.add_theme_stylebox_override("panel", _button_style(Color(0.035, 0.045, 0.045, 0.97)))
	parent.add_child(inventory_panel)
	var heading := _label(inventory_panel, "ЛИЧНОЕ СНАРЯЖЕНИЕ", Vector2(22, 18), Vector2(330, 34), 22, Color("c4a477"))
	var close := _button(inventory_panel, "×", Vector2(360, 12), Vector2(42, 40))
	close.pressed.connect(_toggle_inventory)
	inventory_text = _label(inventory_panel, "", Vector2(24, 72), Vector2(365, 320), 18, Color("d7d4c8"))
	inventory_text.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	inventory_panel.visible = false
	_refresh_inventory()

func _toggle_inventory() -> void:
	if inventory_panel == null:
		return
	inventory_panel.visible = not inventory_panel.visible
	_refresh_inventory()

func _add_inventory_item(item_id: String) -> void:
	var names := {
		"clue_ledger":"Журнал сотрудников — список архивированных профилей",
		"clue_tape":"Кассета 2019 — запись первого запуска",
		"clue_badge":"Пропуск №13 — доступ к старому сектору",
		"clue_memo":"Записка Аси — координаты и предупреждение"
	}
	var item_name := str(names.get(item_id, item_id))
	if not inventory_items.has(item_name):
		inventory_items.append(item_name)
	_refresh_inventory()

func _refresh_inventory() -> void:
	if inventory_text == null:
		return
	var lines := ["ОСНОВНОЕ СНАРЯЖЕНИЕ", "• Фонарик — кнопка на экране", "• Наручный хронометр — клавиша R / кнопка ЧАСЫ", "", "НАЙДЕННЫЕ ПРЕДМЕТЫ"]
	for item in inventory_items:
		if item in ["ФОНАРЬ", "ПРОПУСК №13", "СЛУЖЕБНЫЙ ЖУРНАЛ"]:
			continue
		lines.append("• " + item)
	if clues.size() == 0:
		lines.append("Пока пусто. Ищи документы и записи на этаже.")
	lines.append("")
	lines.append("СОБРАНО УЛИК: %d / 4" % clues.size())
	inventory_text.text = "\n".join(lines)
'''
    anchor = "\nfunc _build_dialogue(parent: Control) -> void:\n"
    if anchor not in g:
        raise SystemExit("Inventory UI insertion point missing.")
    g = g.replace(anchor, "\n" + inventory_func + anchor, 1)

    clue_anchor = "\t\t\tclues.append(action_id)\n"
    if clue_anchor not in g:
        raise SystemExit("Clue collection anchor missing.")
    g = g.replace(clue_anchor, clue_anchor + "\t\t\t_add_inventory_item(action_id)\n", 1)

# ---------- Live watch time and mirror updates ----------
if "_update_restroom_mirror()" not in g[g.find("func _process"):g.find("func _build_environment")]:
    g = g.replace("\tambient_clock += delta\n", "\tambient_clock += delta\n\t_update_restroom_mirror()\n", 1)

old_clock = '''\tvar elapsed := NIGHT_DURATION - night_time_left
\tvar game_minutes := int((elapsed / NIGHT_DURATION) * 360.0)
\tvar hour := 0 + int(game_minutes / 60)
\tvar minute := game_minutes % 60
\tclock_label.text = "СМЕНА %02d  |  %02d:%02d" % [night_number, 0 if hour == 0 else hour, minute]
'''
new_clock = '''\tvar elapsed := NIGHT_DURATION - night_time_left
\tvar game_minutes := clampi(int((elapsed / NIGHT_DURATION) * 360.0), 0, 360)
\tvar hour := int(game_minutes / 60)
\tvar minute := game_minutes % 60
\tvar time_string := "%02d:%02d" % [hour, minute]
\tclock_label.text = "СМЕНА %02d  |  %s" % [night_number, time_string]
\tif player != null:
\t\tplayer.set_watch_time(time_string)
'''
if old_clock not in g:
    raise SystemExit("Existing night HUD clock formula not found.")
g = g.replace(old_clock, new_clock, 1)
g = g.replace('''\t\tclock_label.text = "ДНЕВНОЙ ПЕРЕРЫВ  |  00:%02d" % maxi(0, int(ceil(day_time_left)))
''', '''\t\tclock_label.text = "ДНЕВНОЙ ПЕРЕРЫВ  |  00:%02d" % maxi(0, int(ceil(day_time_left)))
\t\tif player != null:
\t\t\tplayer.set_watch_time("ДЕНЬ")
''', 1)

player_path.write_text(p, encoding="utf-8")
game_path.write_text(g, encoding="utf-8")
print("Added reflected player body, visible first-person legs, working restroom mirror, raised live wristwatch and evidence inventory.")
