from pathlib import Path
import sys
root = Path(sys.argv[1])
game_path = root / "scripts/game.gd"
player_path = root / "scripts/player.gd"
g = game_path.read_text(encoding="utf-8")
p = player_path.read_text(encoding="utf-8")

if "var joystick_style := 0" not in g:
    g = g.replace("var sensitivity_scale := 1.0\n", """var sensitivity_scale := 1.0
var joystick_style := 0
var joystick_size := 1.0
var joystick_control: Control
var joystick_base: Panel
var joystick_knob: Panel
var interact_button: Button
""", 1)

g = g.replace('var interact_btn := _button(hud, "E  /  ВЗАИМОДЕЙСТВИЕ", Vector2(0, 0), Vector2(240, 56))', 'interact_button = _button(hud, "ОСМОТРЕТЬ / ВЗЯТЬ", Vector2(0, 0), Vector2(240, 56))', 1)
for a,b in [
("interact_btn.anchor_left", "interact_button.anchor_left"),
("interact_btn.anchor_right", "interact_button.anchor_right"),
("interact_btn.anchor_top", "interact_button.anchor_top"),
("interact_btn.anchor_bottom", "interact_button.anchor_bottom"),
("interact_btn.position = Vector2(-258, -86)", "interact_button.position = Vector2(-258, -86)\n\tinteract_button.visible = false"),
("interact_btn.pressed.connect(try_interact)", "interact_button.pressed.connect(try_interact)")
]:
    g = g.replace(a,b,1)

start = g.index("func _build_mobile_controls(parent: Control) -> void:")
end = g.index("\nfunc _bind_hold(", start)
mobile = r'''func _build_mobile_controls(parent: Control) -> void:
	var look_area := Control.new()
	look_area.anchor_left = 0.43
	look_area.anchor_right = 0.93
	look_area.anchor_top = 0.0
	look_area.anchor_bottom = 0.77
	look_area.mouse_filter = Control.MOUSE_FILTER_STOP
	look_area.z_index = 1
	look_area.gui_input.connect(func(event: InputEvent): player.handle_look_input(event))
	parent.add_child(look_area)
	joystick_control = Control.new()
	joystick_control.name = "VirtualJoystick"
	joystick_control.position = Vector2(28, -206)
	joystick_control.anchor_top = 1.0
	joystick_control.anchor_bottom = 1.0
	joystick_control.size = Vector2(180, 180)
	joystick_control.mouse_filter = Control.MOUSE_FILTER_STOP
	joystick_control.z_index = 8
	parent.add_child(joystick_control)
	joystick_base = Panel.new()
	joystick_base.mouse_filter = Control.MOUSE_FILTER_IGNORE
	joystick_control.add_child(joystick_base)
	joystick_knob = Panel.new()
	joystick_knob.mouse_filter = Control.MOUSE_FILTER_IGNORE
	joystick_control.add_child(joystick_knob)
	joystick_control.gui_input.connect(_handle_joystick_input)
	_apply_joystick_settings()

func _joystick_stylebox(color: Color, radius: int, border: int) -> StyleBoxFlat:
	var style := StyleBoxFlat.new()
	style.bg_color = color
	style.border_color = Color(0.70, 0.63, 0.49, 0.78)
	style.set_border_width_all(border)
	style.set_corner_radius_all(radius)
	return style

func _apply_joystick_settings() -> void:
	if joystick_control == null or joystick_base == null or joystick_knob == null:
		return
	var diameter := 180.0 * joystick_size
	joystick_control.size = Vector2(diameter, diameter)
	joystick_base.position = Vector2.ZERO
	joystick_base.size = joystick_control.size
	var knob_diameter := diameter * 0.40
	joystick_knob.size = Vector2(knob_diameter, knob_diameter)
	joystick_knob.position = (joystick_control.size - joystick_knob.size) * 0.5
	var base_radius := 90 if joystick_style == 0 else (24 if joystick_style == 1 else 12)
	var knob_radius := int(knob_diameter * 0.5) if joystick_style != 1 else 12
	var base_color := Color(0.10, 0.14, 0.15, 0.62)
	if joystick_style == 1:
		base_color = Color(0.15, 0.18, 0.18, 0.72)
	elif joystick_style == 2:
		base_color = Color(0.07, 0.09, 0.10, 0.48)
	joystick_base.add_theme_stylebox_override("panel", _joystick_stylebox(base_color, base_radius, 2))
	joystick_knob.add_theme_stylebox_override("panel", _joystick_stylebox(Color(0.72, 0.64, 0.48, 0.92), knob_radius, 2))

func _handle_joystick_input(event: InputEvent) -> void:
	if player == null or player.controls_locked:
		return
	if event is InputEventScreenTouch:
		if event.pressed:
			_update_joystick(event.position)
		else:
			joystick_knob.position = (joystick_control.size - joystick_knob.size) * 0.5
			player.set_mobile_move_vector(Vector2.ZERO)
	elif event is InputEventScreenDrag:
		_update_joystick(event.position)

func _update_joystick(local_position: Vector2) -> void:
	var center := joystick_control.size * 0.5
	var radius := joystick_control.size.x * 0.34
	var offset := local_position - center
	if offset.length() > radius:
		offset = offset.normalized() * radius
	var direction := Vector2(offset.x / radius, offset.y / radius)
	if direction.length() < 0.12:
		direction = Vector2.ZERO
	joystick_knob.position = center + offset - joystick_knob.size * 0.5
	player.set_mobile_move_vector(direction)
'''
g = g[:start] + mobile + g[end:]

old = '''func _update_interaction_prompt() -> void:
	var found := _get_interactable()
	if found:
		prompt_label.text = "[E]  " + found.prompt
	else:
		prompt_label.text = ""
'''
new = '''func _update_interaction_prompt() -> void:
	var found := _get_interactable()
	if found:
		var is_clue := str(found.action_id).begins_with("clue_")
		var already_taken := clues.has(str(found.action_id))
		prompt_label.text = ("[E]  ВЗЯТЬ УЛИКУ: " if is_clue and not already_taken else "[E]  ОСМОТРЕТЬ: ") + found.prompt
		if interact_button != null:
			interact_button.visible = true
			interact_button.text = "УЛИКА  +" if is_clue and not already_taken else "ОСМОТРЕТЬ"
	else:
		prompt_label.text = ""
		if interact_button != null:
			interact_button.visible = false
'''
if old not in g:
    raise Error("Interaction prompt anchor missing")
g = g.replace(old,new,1)

needle = '''	mesh.mesh = box
	mesh.material_override = _mat(color, 0.35, 0.35, color * 0.14)
	body.add_child(mesh)
'''
replacement = '''	mesh.mesh = box
	mesh.material_override = _mat(color, 0.35, 0.35, color * 0.14)
	body.add_child(mesh)
	if action_id.begins_with("clue_"):
		if action_id == "clue_ledger":
			box.size = Vector3(0.58, 0.10, 0.42)
		elif action_id == "clue_tape":
			box.size = Vector3(0.34, 0.12, 0.24)
		elif action_id == "clue_badge":
			box.size = Vector3(0.24, 0.035, 0.34)
		elif action_id == "clue_memo":
			box.size = Vector3(0.38, 0.025, 0.30)
		mesh.position = Vector3(0, -0.48, 0)
		var clue_glow := OmniLight3D.new()
		clue_glow.position = Vector3(0, 0.12, 0)
		clue_glow.light_color = Color("d9b66f")
		clue_glow.light_energy = 0.22
		clue_glow.omni_range = 1.8
		clue_glow.shadow_enabled = false
		body.add_child(clue_glow)
'''
if needle not in g:
    raise Error("Clue mesh anchor missing")
g = g.replace(needle,replacement,1)

settings_anchor = '''	var help := _label(settings_panel, "WASD / экранные кнопки — движение; свайп — обзор; E — действие; F — фонарь.", Vector2(38, 366), Vector2(675, 48), 13, Color("8e9992"))
'''
settings_new = '''	_label(settings_panel, "ВИД ДЖОЙСТИКА", Vector2(38, 350), Vector2(250, 28), 16, Color("c4a477"))
	var joystick_picker := OptionButton.new()
	joystick_picker.position = Vector2(300, 342)
	joystick_picker.size = Vector2(400, 40)
	joystick_picker.add_item("КРУГЛЫЙ — КЛАССИКА", 0)
	joystick_picker.add_item("КВАДРАТНЫЙ — ТОЧНЫЙ", 1)
	joystick_picker.add_item("МИНИМАЛЬНЫЙ — КОМПАКТНЫЙ", 2)
	joystick_picker.select(joystick_style)
	joystick_picker.item_selected.connect(func(i: int):
		joystick_style = i
		_apply_joystick_settings()
		_save_game_settings()
	)
	settings_panel.add_child(joystick_picker)
	_label(settings_panel, "РАЗМЕР ДЖОЙСТИКА", Vector2(38, 402), Vector2(250, 28), 16, Color("c4a477"))
	var joystick_scale := HSlider.new()
	joystick_scale.position = Vector2(300, 398)
	joystick_scale.size = Vector2(340, 34)
	joystick_scale.min_value = 0.70
	joystick_scale.max_value = 1.40
	joystick_scale.step = 0.05
	joystick_scale.value = joystick_size
	joystick_scale.value_changed.connect(func(v: float):
		joystick_size = v
		_apply_joystick_settings()
		_save_game_settings()
	)
	settings_panel.add_child(joystick_scale)
	var help := _label(settings_panel, "Слева — движение; справа — обзор. Наведи взгляд на предмет и нажми «ОСМОТРЕТЬ / ВЗЯТЬ».", Vector2(38, 438), Vector2(675, 34), 12, Color("8e9992"))
'''
if settings_anchor not in g:
    raise Error("Settings help anchor missing")
g = g.replace(settings_anchor,settings_new,1)
g = g.replace("settings_panel.size = Vector2(760, 570)","settings_panel.size = Vector2(760, 610)",1)
g = g.replace("Vector2(38, 468), Vector2(300, 54)","Vector2(38, 500), Vector2(300, 48)",1)
g = g.replace("Vector2(360, 468), Vector2(340, 54)","Vector2(360, 500), Vector2(340, 48)",1)

g = g.replace('''		master_volume = float(cfg.get_value("audio", "volume", 0.8))
''','''		master_volume = float(cfg.get_value("audio", "volume", 0.8))
		joystick_style = clampi(int(cfg.get_value("controls", "joystick_style", 0)), 0, 2)
		joystick_size = clampf(float(cfg.get_value("controls", "joystick_size", 1.0)), 0.70, 1.40)
''',1)
g = g.replace('''	cfg.set_value("audio", "volume", master_volume)
	cfg.save("user://pererabotka_settings.cfg")
''','''	cfg.set_value("audio", "volume", master_volume)
	cfg.set_value("controls", "joystick_style", joystick_style)
	cfg.set_value("controls", "joystick_size", joystick_size)
	cfg.save("user://pererabotka_settings.cfg")
''',1)
g = g.replace('''	master_volume = 0.8
	player.mouse_sensitivity = 0.0022
''','''	master_volume = 0.8
	joystick_style = 0
	joystick_size = 1.0
	_apply_joystick_settings()
	player.mouse_sensitivity = 0.0022
''',1)
g = g.replace('''	_build_mobile_controls(hud)
	_build_inventory_ui(hud)
''','''	_build_mobile_controls(hud)
	_build_inventory_ui(hud)
	_apply_joystick_settings()
''',1)
g = g.replace('''		joystick_size = clampf(float(cfg.get_value("controls", "joystick_size", 1.0)), 0.70, 1.40)
		joystick_style = clampi(joystick_style, 0, 2)
		_apply_joystick_settings()
''','''		joystick_style = clampi(joystick_style, 0, 2)
		joystick_size = clampf(joystick_size, 0.70, 1.40)
''',1)

if "var mobile_move_vector := Vector2.ZERO" not in p:
    p = p.replace("var mobile_look := false\n","var mobile_look := false\nvar mobile_move_vector := Vector2.ZERO\n",1)
    p = p.replace('''	var input_dir := Input.get_vector("move_left", "move_right", "move_forward", "move_back")
''','''	var input_dir := Input.get_vector("move_left", "move_right", "move_forward", "move_back")
	if mobile_move_vector.length_squared() > input_dir.length_squared():
		input_dir = mobile_move_vector
''',1)
    p = p.replace('''func set_mobile_action(action: String, pressed: bool) -> void:
''','''func set_mobile_move_vector(value: Vector2) -> void:
	mobile_move_vector = value.limit_length(1.0)

func set_mobile_action(action: String, pressed: bool) -> void:
''',1)

g = g.replace('''	player.mouse_sensitivity = 0.0022 * sensitivity_scale
''','''	_apply_joystick_settings()
	player.mouse_sensitivity = 0.0022 * sensitivity_scale
''',1)
game_path.write_text(g,encoding="utf-8")
player_path.write_text(p,encoding="utf-8")
print("Added joystick customization, persistent settings, contextual clue pickup prompt and distinct clue props.")
