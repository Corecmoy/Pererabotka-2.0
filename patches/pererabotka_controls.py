from pathlib import Path
import sys
root = Path(sys.argv[1])

player_path = root / "scripts/player.gd"
game_path = root / "scripts/game.gd"
player = player_path.read_text(encoding="utf-8")
game = game_path.read_text(encoding="utf-8")

start = player.index("func _unhandled_input(event: InputEvent) -> void:")
end = player.index("\nfunc _physics_process(delta: float) -> void:", start)
new_input = '''func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
		if not OS.has_feature("mobile") and game != null and game.mode in ["night", "day"] and not controls_locked:
			Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
		return
	if event is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		if not controls_locked:
			_apply_look(event.relative, mouse_sensitivity)
		return
	if event.is_action_pressed("ui_cancel"):
		if Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
			Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
		elif game != null and game.mode == "night":
			game._pause_game()

func handle_look_input(event: InputEvent) -> void:
	if controls_locked:
		return
	if event is InputEventScreenTouch:
		if event.pressed:
			mobile_look = true
			last_touch = event.position
		else:
			mobile_look = false
	elif event is InputEventScreenDrag and mobile_look:
		_apply_look(event.relative, 0.0035)

func _apply_look(relative: Vector2, sensitivity: float) -> void:
	rotate_y(-relative.x * sensitivity)
	look_pitch = clampf(look_pitch - relative.y * sensitivity, -1.30, 1.30)
	camera.rotation.x = look_pitch

func capture_mouse() -> void:
	if not OS.has_feature("mobile"):
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
'''
player = player[:start] + new_input + player[end:]

needle = "func _build_mobile_controls(parent: Control) -> void:\n"
insert = '''func _build_mobile_controls(parent: Control) -> void:
	var look_area := Control.new()
	look_area.anchor_left = 0.43
	look_area.anchor_right = 0.93
	look_area.anchor_top = 0.0
	look_area.anchor_bottom = 0.77
	look_area.mouse_filter = Control.MOUSE_FILTER_STOP
	look_area.z_index = 1
	look_area.gui_input.connect(func(event: InputEvent): player.handle_look_input(event))
	parent.add_child(look_area)
'''
if needle not in game:
    raise SystemExit("mobile controls anchor not found")
game = game.replace(needle, insert, 1)

old = '''	dialogue_speaker = _label(dialogue_panel, "", Vector2(24, 14), Vector2(900, 28), 18, Color("c4a477"))
	dialogue_text = _label(dialogue_panel, "", Vector2(24, 48), Vector2(900, 112), 21, Color("eee7d6"))
	dialogue_text.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	dialogue_panel.visible = false
'''
new = '''	dialogue_speaker = _label(dialogue_panel, "", Vector2(24, 14), Vector2(900, 28), 18, Color("c4a477"))
	dialogue_text = _label(dialogue_panel, "", Vector2(24, 48), Vector2(735, 112), 21, Color("eee7d6"))
	dialogue_text.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	var skip_button := _button(dialogue_panel, "ПРОПУСТИТЬ  ▶", Vector2(778, 132), Vector2(158, 38))
	skip_button.add_theme_font_size_override("font_size", 14)
	skip_button.pressed.connect(_advance_dialogue)
	dialogue_panel.visible = false
'''
if old not in game:
    raise SystemExit("dialogue UI anchor not found")
game = game.replace(old, new, 1)

if "func _unhandled_input(event: InputEvent) -> void:" not in game:
    anchor = "func _build_environment() -> void:\n"
    handler = '''func _unhandled_input(event: InputEvent) -> void:
	if dialogue_active and event is InputEventKey and event.pressed and not event.echo:
		if event.keycode in [KEY_SPACE, KEY_ENTER, KEY_KP_ENTER, KEY_E]:
			_advance_dialogue()
			get_viewport().set_input_as_handled()

'''
    if anchor not in game:
        raise SystemExit("game input insertion anchor not found")
    game = game.replace(anchor, handler + anchor, 1)

old = '''func _night_go_live() -> void:
	player.controls_locked = false
	if not OS.has_feature("mobile"):
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
'''
new = '''func _night_go_live() -> void:
	player.controls_locked = false
	player.capture_mouse()
'''
if old in game:
    game = game.replace(old, new, 1)

player_path.write_text(player, encoding="utf-8")
game_path.write_text(game, encoding="utf-8")
print("Applied mobile swipe look, desktop mouse capture, vertical camera clamp and skippable dialogue.")
